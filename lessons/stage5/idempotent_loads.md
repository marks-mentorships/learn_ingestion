# Running twice must be safe

Every pipeline runs twice one day. A request times out and the job retries. An reruns yesterday after a bug. Linh asks for last week again, so you load old days once more. That last one is called a **backfill**.

A load is **idempotent** when the second run changes nothing. Running it twice gives the same tables as running it once.

![The 44 payments of 2020-01-11 loaded twice. Appending gives 44 rows and then 88, and the sum doubles. Merging on payment_id gives 44 and then 44.](../../images/stage5/idempotent_loads/01_append_or_merge.png)

## Try the examples

Each example on this page is a small Python program. It uses its own database in memory, so it touches none of your files. To run one, stay in the course folder with the environment active, type `python - <<'EOF'`, paste the program, then type `EOF` on its own line.

## What appending does

This loads the 500 bookings of day 1, then loads them again:

```python
import duckdb
from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings

con = duckdb.connect()
create_bookings_table(con, "log")
for run in (1, 2):
    insert_bookings(con, "log", load_day(1))
    print("run", run, con.execute("SELECT count(*), sum(amount) FROM log").fetchone())
```

```
run 1 (500, 918850000)
run 2 (1000, 1837700000)
```

The second run raised no error. The revenue is now twice as large. Nothing tells Linh that the number is wrong.

A **key** is the column that identifies one row. For a booking it is `id`. Ways 1 and 2 below use the key to know which rows are "the same" row. Way 3 replaces a whole day instead.

## Way 1: append to a log, keep the latest version

Keep appending to a **raw** table. Treat it as a log of every version you ever fetched. Then build a **staging** table with one row per booking.

`row_number()` is a **window function**: it computes a value for each row from a group of rows, without merging them. Here it numbers the versions of each booking, newest first. `QUALIFY` filters on that number.

```python
import duckdb

con = duckdb.connect()
con.sql("""
CREATE TABLE log AS SELECT * FROM (VALUES
    (401, 'paid',      TIMESTAMP '2020-01-09 08:30:00'),
    (502, 'pending',   TIMESTAMP '2020-01-11 00:10:00'),
    (401, 'cancelled', TIMESTAMP '2020-01-11 01:00:00')
) AS t(id, status, updated_at)
""")
con.sql("""
SELECT id, status, updated_at
FROM log
QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC) = 1
ORDER BY id
""").show()
```

```
┌───────┬───────────┬─────────────────────┐
│  id   │  status   │     updated_at      │
│ int32 │  varchar  │      timestamp      │
├───────┼───────────┼─────────────────────┤
│   401 │ cancelled │ 2020-01-11 01:00:00 │
│   502 │ pending   │ 2020-01-11 00:10:00 │
└───────┴───────────┴─────────────────────┘
```

- `PARTITION BY id` starts the numbering again for each booking.
- `ORDER BY updated_at DESC` gives number 1 to the newest version.
- `= 1` keeps only that one.

The log still grows when you load twice. The staging table does not change, and that is the table people query.

Two versions can have the same `updated_at`. Then the order between them is not defined. Add a second column to `ORDER BY` to decide, such as the number of the batch.

## Way 2: merge on the key

`MERGE INTO` compares a batch with a table, row by row, on a condition. Known rows are updated. New rows are inserted. This is also called an **upsert**.

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE bookings (id BIGINT, status VARCHAR)")
con.execute("INSERT INTO bookings VALUES (401, 'paid')")
con.execute("CREATE TABLE batch (id BIGINT, status VARCHAR)")
con.execute("INSERT INTO batch VALUES (401, 'cancelled'), (502, 'pending')")

merge = """
MERGE INTO bookings AS t
USING batch AS s
ON t.id = s.id
WHEN MATCHED THEN UPDATE SET status = s.status
WHEN NOT MATCHED THEN INSERT (id, status) VALUES (s.id, s.status)
"""
for run in (1, 2):
    con.execute(merge)
    print("run", run, con.execute("SELECT * FROM bookings ORDER BY id").fetchall())
```

```
run 1 [(401, 'cancelled'), (502, 'pending')]
run 2 [(401, 'cancelled'), (502, 'pending')]
```

- `ON t.id = s.id` says when two rows are the same booking. `t` is the target table, `s` is the source batch.
- `WHEN MATCHED` handles a booking you already have.
- `WHEN NOT MATCHED` handles a new one.

Two rules:

- **One row per key in the batch.** With two new rows for one id, `MERGE` inserts both. If the table has a primary key, it fails with a constraint error instead. If the id is already in the table, there is no error, even with a primary key. `MERGE` keeps one of the two rows, and it may not be the newest. Use Way 1 on the batch first.
- **Old must not beat new.** Someone can replay an old batch. The example above would then write old values over new ones. A condition can follow `MATCHED`, written `WHEN MATCHED AND <condition> THEN`. Compare the `updated_at` of the two rows there.

## Way 3: delete a day, insert it again

Some data has no `updated_at`. The payment files are one file per day, and a payment never changes. The file is the whole truth about its day. So delete that day, then insert the file.

A merge on `payment_id` would also work for new and repeated rows. But if someone sends a corrected file with one payment fewer, a merge keeps the old payment. Delete and insert removes it.

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE visits (day DATE, page VARCHAR)")
day = "2020-01-11"
rows = [(day, "home"), (day, "search")]

for run in (1, 2):
    con.execute("DELETE FROM visits WHERE day = CAST(? AS DATE)", [day])
    con.executemany("INSERT INTO visits VALUES (?, ?)", rows)
    print("run", run, con.execute("SELECT count(*) FROM visits").fetchone()[0])
```

```
run 1 2
run 2 2
```

Values go into SQL as **parameters**: write `?` and pass a list. A file path can be a parameter too, as in `read_json(?)`. Do not paste values into the SQL text yourself.

## Transactions

Way 3 has a gap. If the program stops after the `DELETE`, the day is gone. A **transaction** closes the gap. It is a group of statements that succeed or fail together.

- `BEGIN` starts it.
- `COMMIT` saves all of it.
- `ROLLBACK` undoes all of it.

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE visits (page VARCHAR NOT NULL)")
con.execute("INSERT INTO visits VALUES ('home')")

con.execute("BEGIN")
try:
    con.execute("DELETE FROM visits")
    con.execute("INSERT INTO visits VALUES (NULL)")  # breaks NOT NULL
    con.execute("COMMIT")
except duckdb.Error as e:
    print(e)
    try:
        con.execute("SELECT 1")
    except duckdb.Error as again:
        print(again)
    con.execute("ROLLBACK")

print(con.execute("SELECT * FROM visits").fetchall())
```

```
Constraint Error: NOT NULL constraint failed: visits.page
TransactionContext Error: Current transaction is aborted (please ROLLBACK)
[('home',)]
```

The `DELETE` ran, then the `INSERT` failed. After an error, DuckDB refuses every statement until `ROLLBACK`. After the rollback, the row is back.

In a real load, catch the error, roll back, and then `raise` it again. If you hide it, the job looks successful.

## Rows and state belong together

The **state** is the saved **watermark**: the largest `updated_at` you have loaded. Think of the two ways to save them apart:

- Rows saved, watermark not: the next run fetches the same rows again. A merge can live with that.
- Watermark saved, rows not: the next run starts after rows you do not have. They are lost, and nothing tells you.

Put both in one transaction. Then both are saved, or neither is.

`source/warehouse.py` already has `upsert_bookings`, `read_state` and `write_state`. `upsert_bookings` is a finished merge, so it answers part of this stage. Try your own first. The file is there so that you can go on if you skip an exercise.

## Common mistakes

- Appending on every run and summing the raw table.
- Merging a batch that has two rows for one id.
- Updating on every match, so a replayed old batch wins.
- Deleting and inserting without a transaction.
- Catching the error, rolling back, and not raising it again.
- Saving the watermark outside the transaction.

Press `n` and do the exercise.
