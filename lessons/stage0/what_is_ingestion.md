# What data ingestion is

Linh, the founder, asks: "How many bookings did we have yesterday?"

An, the analyst, knows where the answer is. The bookings are rows in the database of the app that Tuan built. But that database runs the app. A heavy question there makes the app slow for guests.

So An needs a copy in a second database, made for questions. That database is the **warehouse**. In this course it is a DuckDB file on your computer.

**Ingestion** is how the data gets there. It has two steps, extract and load.

![Tuan's app database behind the booking API, a CSV sheet and a payments file are extracted, then loaded into raw_bookings in the DuckDB warehouse. After that come stg_bookings and Linh's chart.](../../images/stage0/what_is_ingestion/01_extract_and_load.png)

## Extract

**Extract** means: get a copy of the data out of its **source**, the system it comes from.

An has three sources:

- the booking API, which answers with the rows of Tuan's app database
- a CSV file of listings, typed by hand
- one file of payments per day

## Load

**Load** means: put that copy into the warehouse.

Here is booking 44 as the API sends it:

```json
{"id": 44, "user_id": 5, "listing_id": 2, "status": "paid", "nights": 2, "amount": 1240000,
 "contact": {"country": "VN", "language": "vi"}, "extras": [],
 "created_at": "2020-01-04T09:30:00Z", "updated_at": "2020-01-04T09:30:00Z"}
```

And here it is after a load into a table named `raw_bookings`. Your first load keeps only four of the fields:

```text
┌───────┬─────────┬────────────┬─────────────────────┐
│  id   │ user_id │ listing_id │     created_at      │
│ int32 │  int32  │   int32    │      timestamp      │
├───────┼─────────┼────────────┼─────────────────────┤
│    44 │       5 │          2 │ 2020-01-04 09:30:00 │
└───────┴─────────┴────────────┴─────────────────────┘
```

## ETL and ELT

To **transform** data is to change it into the shape people need, such as real types and clear names. The order of the steps gives two names:

- **ETL**: extract, transform, load. You change the data before it reaches the warehouse.
- **ELT**: extract, load, transform. You load first and change the data inside the warehouse.

This course loads first. A table with the data as the source sent it is a **raw** table, and its name starts with `raw_`. A cleaned table made from it is a **staging** table, and its name starts with `stg_`.

Why keep the raw copy? Suppose your transformation has a mistake. You fix it and run it again on the raw rows. You do not ask the source again. The source may no longer hold the old values.

## What makes it hard

Copying three rows is easy. Doing it every day is not:

- The API gives a long list in parts, called pages (stage 2).
- Requests fail (stage 3).
- You want only the rows that changed (stage 4).
- A job runs twice and must not double anything (stage 5).
- The source changes its shape (stage 6).

## DuckDB from Python

You need four calls for the first load. This example uses a small table of cities:

```python
import duckdb

conn = duckdb.connect()   # no file name: a database in memory
conn.execute("CREATE TABLE IF NOT EXISTS cities (id INTEGER, name VARCHAR)")
conn.executemany("INSERT INTO cities VALUES (?, ?)", [[1, "Hanoi"], [2, "Da Nang"]])

print(conn.execute("SELECT count(*) FROM cities").fetchone())
print(conn.execute("SELECT * FROM cities ORDER BY id").fetchall())
```

```text
(2,)
[(1, 'Hanoi'), (2, 'Da Nang')]
```

- `conn.execute(sql)` runs one statement.
- `conn.executemany(sql, list_of_rows)` runs the statement once per row. Each `?` takes one value of the row, in order. The list must not be empty.
- `.fetchone()` returns the first result row as a tuple. So a count is `.fetchone()[0]`.
- `.fetchall()` returns all result rows as a list of tuples.

`IF NOT EXISTS` matters on the second run. A plain `CREATE TABLE` fails when the table is already there:

```text
Catalog Error: Table with name "cities" already exists!
```

With `IF NOT EXISTS`, DuckDB keeps the table and its rows, and goes on. An insert after it adds rows again. It does not check whether they are already there. Stage 5 fixes that.

Pressing `v` checks your code with its own database. It does not fill your warehouse. To do that after `first_load` passes, run the file yourself:

```bash
python -m exercises.stage0.first_load
```

It prints `3 rows in raw_bookings`. Run it again and it prints `6 rows in raw_bookings`: the same three bookings, twice.

## The course keys

The course waits for one letter and then **Enter**. So when a page says "press `v`", type `v` and press Enter. Without Enter, nothing happens, and the next letter joins the first.

## Setup

Run this once in your own terminal tab, inside `~/learn_ingestion`, with the environment active:

```bash
ingestion-learn doctor
```

```text
PASS  Python 3.11 or newer (found 3.13.15)
PASS  uv is installed
PASS  port 8765 is free
PASS  `curl` is on your PATH
```

Your Python version number can differ. A line that does not say `PASS` names what to fix.

## Common mistakes

- Leaving out `IF NOT EXISTS`. The first run works and the second one fails.
- Writing values into the SQL text with an f-string. Use `?` and pass the values. Quotes and dates then arrive correctly.
- Running `doctor` while the booking API is running. The port check fails, because the API uses port 8765.

Press `n` to move on.
