# Remember where you stopped

An incremental load asks: "What changed since last time?" To ask that, An's pipeline must know when "last time" was.

## The cursor field

The **cursor field** is a column whose value grows whenever a row is added or changed. Here it is `updated_at`.

Booking 401 was paid on day 1 and cancelled on day 2:

```text
day 1:  id 401  paid       created_at 2020-01-09T08:30:00Z  updated_at 2020-01-09T08:30:00Z
day 2:  id 401  cancelled  created_at 2020-01-09T08:30:00Z  updated_at 2020-01-11T01:00:00Z
```

(Trimmed to four fields.)

- `updated_at` moved. A load that follows it sees the cancellation.
- `created_at` did not move. A load that follows it keeps booking 401 as paid forever.
- `id` never changes, so a load that follows it misses the cancellation too.

## The watermark and the state

The **watermark** is the largest cursor value you have loaded. The **state** is the watermark saved somewhere, so the next run can read it.

Take the largest `updated_at` from the rows you received. Do not use the clock of your computer. Your clock and the clock of Tuan's app can differ, and you would skip rows.

The rows do not always come in order, so look at all of them. These three cases need care:

- **No rows came back.** Keep the watermark you had.
- **First run.** There is no watermark yet. It is `None`.
- **All rows are older than the watermark.** Never move it back.

A short way to get the largest value of a list that may be empty:

```python
max([], default=None)    # None
```

Comparing `None` with text fails with `TypeError: '>' not supported between instances of 'NoneType' and 'str'`. So handle `None` before you compare.

Times such as `2020-01-10T23:59:30Z` compare correctly as text, because all of them have the same format.

## Ties: use "from", not "after"

At the end of day 1, the newest `updated_at` is `2020-01-10T23:59:30Z`. Bookings 498, 499 and 500 share it. Booking 501 was saved in that same second, but the API shows it only on day 2, after your first run.

![A time line of updated_at. Bookings 498, 499 and 500 sit on the watermark 23:59:30, and booking 501, circled in blue, sits on it too. Asking for later than the watermark loses 501. Asking from the watermark on gets it.](../../images/stage4/cursors_and_state/01_tie_on_watermark.png)

If you ask for rows **later than** the watermark (`>`), booking 501 is lost forever. Ask for rows **from** the watermark on (`>=`). Some rows then come twice, and that is the price.

The API parameter `updated_since` means `>=`. Run the API with `--day 2` in your second tab, then ask for 3 rows:

```bash
curl -H "Authorization: Bearer learn-key" "http://127.0.0.1:8765/v2/bookings?limit=3&updated_since=2020-01-10T23:59:30Z"
```

The answer, trimmed to the ids and `updated_at`:

```text
498  2020-01-10T23:59:30Z
499  2020-01-10T23:59:30Z
500  2020-01-10T23:59:30Z
"next_cursor": "MjAyMC0wMS0xMFQyMzo1OTozMFp8NTAw"
```

The next page starts with 501. To see it, add `&cursor=MjAyMC0wMS0xMFQyMzo1OTozMFp8NTAw` inside the quotes:

```text
501  2020-01-10T23:59:30Z
502  2020-01-11T00:10:00Z
503  2020-01-11T00:45:00Z
```

Two things here have the word "cursor". The **page cursor** (`next_cursor`) only moves you to the next page of one answer. The **watermark** is what you keep between runs.

Asking with `updated_since=2020-01-10T23:59:31Z`, one second later, gives 64 rows instead of 68. Booking 501 is not among them.

## Save the state in a table

Keep one row per **stream**, a kind of data you load, such as `bookings`:

```sql
CREATE TABLE IF NOT EXISTS _ingest_state (
    stream VARCHAR PRIMARY KEY,
    cursor_value VARCHAR NOT NULL
)
```

`PRIMARY KEY` means a stream can have only one row. A second plain `INSERT` for `bookings` fails:

```text
Constraint Error: Duplicate key "stream: bookings" violates primary key constraint.
```

`INSERT OR REPLACE` overwrites the row instead. Pass values with `?`:

```python
conn.execute("INSERT OR REPLACE INTO _ingest_state VALUES (?, ?)", [stream, cursor_value])
row = conn.execute("SELECT cursor_value FROM _ingest_state WHERE stream = ?", [stream]).fetchone()
```

`fetchone()` returns a tuple, or `None` when there is no row.

## The order of the steps

1. Read the state.
2. Fetch the rows changed since then.
3. Load them.
4. Save the new state.

Save the state **last**. Suppose the load fails after you saved first: the watermark says those rows are done, and they are never fetched again. Saved last, a failure only means the next run fetches them again. A repeated row is better than a lost one.

On the first run there is no state, so `since` is `None` and `fetch_bookings` fetches everything.

## Run it yourself

The last exercise of this stage puts it together. `source/warehouse.py` already has `read_state` and `write_state`, so you can do it even if you skipped that exercise.

With the API on `--day 1`, after you finish it:

```bash
python -m exercises.stage4.incremental_load
```

```text
500 rows fetched
```

Stop the API, start it with `--day 2`, and run the same command twice:

```text
68 rows fetched
1 rows fetched
```

The single row is the one on the new watermark, `2020-01-11T22:20:00Z`. Now look at the log:

```bash
python -m source.warehouse "SELECT count(*) AS rows_in_log, count(DISTINCT id) AS bookings FROM raw_bookings_log"
```

```text
┌─────────────┬──────────┐
│ rows_in_log │ bookings │
│    int64    │  int64   │
├─────────────┼──────────┤
│         569 │      540 │
└─────────────┴──────────┘
```

There are more rows than bookings. A log keeps every version: booking 401 is in it as paid and as cancelled. Ties also come twice. Stage 5 makes one row per booking.

Your numbers differ if you ran the exercise before. To start again from nothing, delete `work/warehouse.duckdb`. That removes everything you loaded into it.

## What this does not see

A deleted booking never shows up as a change, so booking 77 stays in your log. A row that arrives late with an old `updated_at` can also be missed. Stage 5 handles both.

## Common mistakes

- Using `created_at` or `id` as the cursor field. Updates are missed.
- Adding a second to the watermark, or asking for `>`. Ties are lost.
- Saving the state before the load.
- Taking the last row's `updated_at` when the rows are not in order.
- Saving the watermark when no rows came back.

Press `n` and do the exercise.
