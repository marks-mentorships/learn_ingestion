# JSON, JSON Lines and folders of files

The payment tool that Linh pays for drops one file per day into `data/files`. An has three of them, from 2020-01-10 to 2020-01-12.

## A JSON array and JSON Lines

A **JSON array** is one big list: `[ {...}, {...} ]`. A reader has to reach the closing `]` to know the file is complete.

**JSON Lines** (`.jsonl`) has one object per line, with no brackets around the file and no commas between lines. A program can add a line at the end, and another can read it line by line.

```bash
head -2 data/files/payments_2020-01-10.jsonl
```

```text
{"payment_id": "pay_0001", "booking_id": 440, "amount": 3330000, "method": {"type": "card", "last4": "1508"}, "paid_at": "2020-01-10T00:37:00Z"}
{"payment_id": "pay_0002", "booking_id": 448, "amount": 850000, "method": {"type": "cash"}, "paid_at": "2020-01-10T00:10:00Z"}
```

`method` is an object inside the object. The cash payment has no `last4` key.

## Read it with read_json

```bash
python -m source.warehouse "DESCRIBE SELECT * FROM read_json('data/files/payments_2020-01-10.jsonl', format = 'newline_delimited')"
```

```text
┌─────────────┬───────────────────────────────────────┬─────────┬─────────┬─────────┬─────────┐
│ column_name │              column_type              │  null   │   key   │ default │  extra  │
│   varchar   │                varchar                │ varchar │ varchar │ varchar │ varchar │
├─────────────┼───────────────────────────────────────┼─────────┼─────────┼─────────┼─────────┤
│ payment_id  │ VARCHAR                               │ YES     │ NULL    │ NULL    │ NULL    │
│ booking_id  │ BIGINT                                │ YES     │ NULL    │ NULL    │ NULL    │
│ amount      │ BIGINT                                │ YES     │ NULL    │ NULL    │ NULL    │
│ method      │ STRUCT("type" VARCHAR, last4 VARCHAR) │ YES     │ NULL    │ NULL    │ NULL    │
│ paid_at     │ TIMESTAMP WITH TIME ZONE              │ YES     │ NULL    │ NULL    │ NULL    │
└─────────────┴───────────────────────────────────────┴─────────┴─────────┴─────────┴─────────┘
```

`format = 'newline_delimited'` says the file is JSON Lines. DuckDB can work this out, but saying it means no guess. (A `work/warehouse.duckdb` that does not exist yet adds one line above the table. That is fine.)

## A nested object is a STRUCT

A **STRUCT** is one column with named fields inside. Reach a field with a dot:

```bash
python -m source.warehouse "SELECT payment_id, method.type, method.last4 FROM read_json('data/files/payments_2020-01-10.jsonl', format = 'newline_delimited') LIMIT 3"
```

```text
┌────────────┬─────────┬─────────┐
│ payment_id │  type   │  last4  │
│  varchar   │ varchar │ varchar │
├────────────┼─────────┼─────────┤
│ pay_0001   │ card    │ 1508    │
│ pay_0002   │ cash    │ NULL    │
│ pay_0003   │ card    │ 5358    │
└────────────┴─────────┴─────────┘
```

A key that is missing on some lines gives `NULL` there. Rename a field with `AS`, such as `method.type AS method_type`.

## Keep time in UTC

The `Z` at the end of `paid_at` means **UTC**, the reference time zone. DuckDB reads the value as `TIMESTAMP WITH TIME ZONE`: a moment in time, printed in the time zone of your computer. The warehouse in this course stores plain `TIMESTAMP` values in UTC.

```bash
python -m source.warehouse "SELECT payment_id, paid_at, CAST(paid_at AS TIMESTAMP) AS plain_cast, paid_at AT TIME ZONE 'UTC' AS utc FROM read_json('data/files/payments_2020-01-10.jsonl', format = 'newline_delimited') WHERE payment_id = 'pay_0037'"
```

On a computer in Hanoi (UTC+7):

```text
┌────────────┬──────────────────────────┬─────────────────────┬─────────────────────┐
│ payment_id │         paid_at          │     plain_cast      │         utc         │
│  varchar   │ timestamp with time zone │      timestamp      │      timestamp      │
├────────────┼──────────────────────────┼─────────────────────┼─────────────────────┤
│ pay_0037   │ 2020-01-11 06:59:30+07   │ 2020-01-11 06:59:30 │ 2020-01-10 23:59:30 │
└────────────┴──────────────────────────┴─────────────────────┴─────────────────────┘
```

- `CAST(paid_at AS TIMESTAMP)` gives your local time. Here the payment moves to the wrong day.
- `paid_at AT TIME ZONE 'UTC'` gives UTC, the same on every computer.

Your `paid_at` and `plain_cast` columns may differ from these. The `utc` column will not.

## Many files at once

A `*` in the path matches any text, so one `read_json` reads all three days. `filename = true` adds a column named `filename` with the file each row came from. DuckDB 2.0 also knows `filename` when you leave the option out, but `SELECT *` then does not show it. Write the option, so the reader sees where the column comes from.

```bash
python -m source.warehouse "SELECT filename, count(*) AS payments, now() AS loaded_at FROM read_json('data/files/payments_*.jsonl', format = 'newline_delimited', filename = true) GROUP BY filename ORDER BY filename"
```

```text
┌──────────────────────────────────────┬──────────┬───────────────────────────────┐
│               filename               │ payments │           loaded_at           │
│               varchar                │  int64   │   timestamp with time zone    │
├──────────────────────────────────────┼──────────┼───────────────────────────────┤
│ data/files/payments_2020-01-10.jsonl │       39 │ 2026-12-22 20:19:50.281299+07 │
│ data/files/payments_2020-01-11.jsonl │       44 │ 2026-12-22 20:19:50.281299+07 │
│ data/files/payments_2020-01-12.jsonl │       36 │ 2026-12-22 20:19:50.281299+07 │
└──────────────────────────────────────┴──────────┴───────────────────────────────┘
```

`now()` is the current time, so yours will be different. It is a `TIMESTAMP WITH TIME ZONE`, and the exercise accepts it as it is.

## Two columns for every load

![Three daily payment files with 39, 44 and 36 rows go into one raw_payments table. Each row keeps the file it came from in source_file and the time of the load in loaded_at.](../../images/stage1/json_files/01_many_files.png)

Add these two to every table you load:

- **source file**: which file the row came from. When a number looks wrong, you know which file to open.
- **load time**: when the row arrived. You can tell today's load from last week's.

## Your turn

Two exercises use this page. Each task is at the top of its file.

- `exercises/stage1/load_jsonl.py`: create `raw_payments` from one day. Done means 39 rows, six columns in the order given, and `paid_at` as a UTC `TIMESTAMP`.
- `exercises/stage1/load_many_files.py`: create `raw_payments` from all three days. Done means 119 rows, each with `source_file` and `loaded_at`.

Write your SQL between the triple quotes, save, and press `v` to check.

## Common mistakes

- Using `CAST(paid_at AS TIMESTAMP)`. It gives your local time, not UTC.
- Writing `method_type` to read the field. The field is `method.type`; `method_type` is the new name after `AS`.
- Typing one file name when the task asks for all three. Use `*`.
- Leaving out the source file. When an amount is wrong, nobody knows which file to open.

Press `n` and do the exercise.
