# What the cursor does not see

An incremental load asks: what changed since my watermark? It reads the **cursor field**, `updated_at`. Two kinds of change get past that question.

## Late rows

On day 2, booking 121 was cancelled at 20:15. The copy of Tuan's app that saved the change was offline. The API showed the change only on day 3. By then your watermark was already 22:20.

A **late row** appears after you loaded newer rows, so its `updated_at` is behind your watermark. Booking 122 is another one, changed at 20:40.

![A time line of 2020-01-11. The watermark is at 22:20. Bookings 121 at 20:15 and 122 at 20:40 appear on day 3 behind it, inside a band from 19:20 to 22:20 labelled lookback, 3 hours.](../../images/stage5/late_and_deleted_rows/01_lookback.png)

## Look back a little

A **lookback** starts the next extract some hours before the watermark. This compares both on day 3. Put it between `python - <<'EOF'` and `EOF`, in the course folder:

```python
from source.api import load_day

day3 = load_day(3)
for since in ("2020-01-11T22:20:00Z", "2020-01-11T19:20:00Z"):
    rows = [r for r in day3 if r["updated_at"] >= since]
    late = [(r["id"], r["status"]) for r in rows if r["id"] in (121, 122)]
    print(since, len(rows), "rows", late)
```

```
2020-01-11T22:20:00Z 46 rows []
2020-01-11T19:20:00Z 56 rows [(121, 'cancelled'), (122, 'cancelled')]
```

Without a lookback you get 46 rows. Booking 121 stays `paid` in your warehouse. With 3 hours you get 56 rows, and you learn that it is `cancelled`.

The extra rows are ones you already have. The merge makes that harmless.

## Calculate with a time

A watermark is text, and Python cannot add hours to text or take them away. Turn it into a `datetime`, calculate, and turn it back. This example moves a time 45 minutes forward:

```python
from datetime import datetime, timedelta

FORMAT = "%Y-%m-%dT%H:%M:%SZ"
moment = datetime.strptime("2020-01-31T23:30:00Z", FORMAT)
print(moment)
print((moment + timedelta(minutes=45)).strftime(FORMAT))
```

```
2020-01-31 23:30:00
2020-02-01T00:15:00Z
```

- `FORMAT` describes the text: `%Y` is the year, `%m` the month, `%d` the day, `%H:%M:%S` the time. `T` and `Z` stand for themselves.
- `datetime.strptime(text, FORMAT)` reads text into a `datetime`.
- `timedelta(minutes=45)` is a length of time. `hours=` and `days=` work too. Add it with `+` and subtract it with `-`.
- `.strftime(FORMAT)` writes the `datetime` as text again.

## How long

Look at how late rows really are in your data. Here, 2 hours would start at 20:20 and catch 122 but miss 121. A longer window costs more rows to fetch and merge. With a safe merge, it never makes the result wrong. A row later than the window is still missed.

## Deleted rows

A **hard delete** removes the row from the source. There is no row left, so there is no `updated_at`. No lookback finds it.

The fix is to compare ids. The API can list every id that exists now, at `/v2/bookings/ids`. An id that you have and the source does not has been deleted.

A Python list goes into DuckDB as **one** parameter. `unnest` turns it into rows: `SELECT unnest(?::BIGINT[])`. This compares the ids of day 2 with those of day 3:

```python
import duckdb
from source.api import load_day

con = duckdb.connect()
yours = [r["id"] for r in load_day(2)]
theirs = [r["id"] for r in load_day(3)]
gone = con.execute(
    """
    SELECT unnest(?::BIGINT[]) AS id
    EXCEPT
    SELECT unnest(?::BIGINT[])
    ORDER BY id
    """,
    [yours, theirs],
).fetchall()
print(gone)
```

```
[(77,), (305,), (460,)]
```

## Mark, do not delete

Do not remove the row from your warehouse. Set a column `is_deleted` to true. This is a **soft delete**. You keep the history, and a report can leave these rows out with `WHERE NOT is_deleted`. If the booking comes back, set it to false again.

## Check the list first

An empty id list does not mean the business has no bookings. It means the extract is broken. If you trust it, you mark every booking as deleted. Raise an error and change nothing.

## A full load now and then

Many teams also run a full load once a week. It fetches everything and replaces the table. That repairs late rows the window missed, and drops deleted rows. It costs more, so it is not the daily run. A full load that replaces the table also loses your `is_deleted` history, unless you keep it elsewhere.

## Common mistakes

- Saving the shifted time as the watermark. Save the largest `updated_at` you loaded. Use the lookback only when you ask.
- Using a lookback with a plain append. The extra rows would be counted twice.
- Expecting a lookback to find deleted rows.
- Deleting rows from the warehouse instead of marking them.
- Trusting an empty id list.

Press `n` and do the exercise.
