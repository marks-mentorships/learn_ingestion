# What dlt takes over

An has built the pipeline by hand: pages, retries, types, upserts and state. It works. It is also a lot of code to look after.

## A library for extract and load

**dlt** is a Python library for extract and load. You give it rows. It creates the tables and loads them.

A **pipeline** is the object that does the loading. You choose these settings:

```python
import dlt

pipeline = dlt.pipeline(
    pipeline_name="demo",
    destination=dlt.destinations.duckdb("work/demo.duckdb"),
    dataset_name="raw",
    pipelines_dir="work/pipelines",
)
pipeline.run(rows, table_name="bookings")
```

- `pipeline_name`: the name dlt uses to remember this pipeline.
- `destination`: where the data goes. Here it is one DuckDB file.
- `dataset_name`: the schema inside the database. The tables are `raw.<name>`.
- `pipelines_dir`: a folder where dlt keeps its working files.

`pipeline.run` does three steps. It **extracts** your rows. It **normalizes** them: it works out the columns and types. Then it **loads** them.

## Nested data becomes columns and tables

Booking 5 has an object, `contact`, and a list, `extras`.

![Booking 5 as nested JSON. It becomes one row in raw.bookings and one row in raw.bookings__extras. The _dlt_id of the booking and the _dlt_parent_id of the extra hold the same value.](../../images/stage7/dlt_basics/01_one_booking_two_tables.png)

- The object becomes columns: `contact__country` and `contact__language`.
- The list becomes its own table, `bookings__extras`, with one row per entry. This is a **child table**.
- `_dlt_id` is a key dlt gives to each row. `_dlt_parent_id` in the child table holds the `_dlt_id` of its parent.

After you finish `first_pipeline`, run it. It loads the 500 bookings of day 1 into `work/dlt_first.duckdb`:

```bash
python -m exercises.stage7.first_pipeline
python -m source.warehouse --db work/dlt_first.duckdb "SHOW ALL TABLES"
```

```text
┌───────────┬─────────┬─────────────────────┬───────────────────────────────────────────────────┬──────────────────────────────────────────────────┬───────────┐
│ database  │ schema  │        name         │                   column_names                    │                   column_types                   │ temporary │
│  varchar  │ varchar │       varchar       │                     varchar[]                     │                    varchar[]                     │  boolean  │
├───────────┼─────────┼─────────────────────┼───────────────────────────────────────────────────┼──────────────────────────────────────────────────┼───────────┤
│ dlt_first │ raw     │ _dlt_loads          │ [load_id, schema_name, status, inserted_at,       │ [VARCHAR, VARCHAR, BIGINT,                       │ false     │
│           │         │                     │  schema_version_hash]                             │  TIMESTAMP WITH TIME ZONE, VARCHAR]              │           │
├───────────┼─────────┼─────────────────────┼───────────────────────────────────────────────────┼──────────────────────────────────────────────────┼───────────┤
│ dlt_first │ raw     │ _dlt_pipeline_state │ [version, engine_version, pipeline_name, state,   │ [BIGINT, BIGINT, VARCHAR, VARCHAR,               │ false     │
│           │         │                     │  created_at, version_hash, _dlt_load_id, _dlt_id] │  TIMESTAMP WITH TIME ZONE, VARCHAR, VARCHAR,     │           │
│           │         │                     │                                                   │  VARCHAR]                                        │           │
├───────────┼─────────┼─────────────────────┼───────────────────────────────────────────────────┼──────────────────────────────────────────────────┼───────────┤
│ dlt_first │ raw     │ _dlt_version        │ [version, engine_version, inserted_at,            │ [BIGINT, BIGINT, TIMESTAMP WITH TIME ZONE,       │ false     │
│           │         │                     │  schema_name, version_hash, schema]               │  VARCHAR, VARCHAR, VARCHAR]                      │           │
├───────────┼─────────┼─────────────────────┼───────────────────────────────────────────────────┼──────────────────────────────────────────────────┼───────────┤
│ dlt_first │ raw     │ bookings            │ [id, user_id, listing_id, status, nights, amount, │ [BIGINT, BIGINT, BIGINT, VARCHAR, BIGINT,        │ false     │
│           │         │                     │  created_at, updated_at, contact__country,        │  BIGINT, TIMESTAMP WITH TIME ZONE,               │           │
│           │         │                     │  contact__language, _dlt_load_id, _dlt_id]        │  TIMESTAMP WITH TIME ZONE, VARCHAR, VARCHAR,     │           │
│           │         │                     │                                                   │  VARCHAR, VARCHAR]                               │           │
├───────────┼─────────┼─────────────────────┼───────────────────────────────────────────────────┼──────────────────────────────────────────────────┼───────────┤
│ dlt_first │ raw     │ bookings__extras    │ [code, price, _dlt_parent_id, _dlt_list_idx,      │ [VARCHAR, BIGINT, VARCHAR, BIGINT, VARCHAR]      │ false     │
│           │         │                     │  _dlt_id]                                         │                                                  │           │
└───────────┴─────────┴─────────────────────┴───────────────────────────────────────────────────┴──────────────────────────────────────────────────┴───────────┘
```

`raw.bookings` has 500 rows and `raw.bookings__extras` has 420. Join them on the two keys:

```bash
python -m source.warehouse --db work/dlt_first.duckdb "SELECT b.id, e.code, e.price FROM raw.bookings b JOIN raw.bookings__extras e ON e._dlt_parent_id = b._dlt_id WHERE b.id = 5"
```

```text
┌───────┬───────────┬────────┐
│  id   │   code    │ price  │
│ int64 │  varchar  │ int64  │
├───────┼───────────┼────────┤
│     5 │ motorbike │ 150000 │
└───────┴───────────┴────────┘
```

Your `_dlt_id` values differ from the ones in the picture. dlt makes new ones.

## Append, replace, merge

`write_disposition` says what a run does with rows that are already in the table.

| Value | What a run does |
| --- | --- |
| `append` (the default) | Adds the new rows below the old ones |
| `replace` | Removes the old rows, then loads the new ones |
| `merge` with `primary_key` | Updates known keys and inserts new keys |

The **primary key** is the column that identifies a row. Pass it as `primary_key="..."`.

- With `append`, loading day 1 and then day 3 gives 1067 rows, not 567.
- `merge` without a `primary_key` does not update anything here. It adds the rows like `append`.
- By default, `merge` deletes the rows that have a matching key and inserts the new ones.

## The tables dlt adds

| Table | What it holds |
| --- | --- |
| `_dlt_loads` | One row for each finished load |
| `_dlt_pipeline_state` | What the pipeline remembers between runs |
| `_dlt_version` | The table and column definitions, one row per version |

## You built it, dlt has it

| You built | dlt has |
| --- | --- |
| `CREATE TABLE` with types | Types found from the data |
| Flattening `contact` and `extras` | Columns and child tables |
| `INSERT` and replace | `write_disposition` |
| A `MERGE` statement | `merge` with `primary_key` |
| A state table | Pipeline state |
| Page loops and retries | REST sources (later in this stage) |

## Two settings in this repo

dlt sends usage reports to its makers by default. This repo turns that off in `.dlt/config.toml`. Keep that file.

Use one database file per pipeline here. Two pipelines that write `raw.bookings` with different `write_disposition` values can break each other. The second one stops with `NOT NULL constraint failed: bookings__extras._dlt_root_id`.

## Common mistakes

- Leaving out `write_disposition`. The default is `append`, so the rows double on the second run.
- Using `merge` without `primary_key`.
- Pointing two pipelines at the same database file.
- Forgetting that nested lists live in a child table. Count `bookings__extras` separately.

## Your turn

Two exercises use this page. Each task is at the top of its file.

- `exercises/stage7/first_pipeline.py`: load bookings with a new pipeline. Done means 500 rows in `raw.bookings` and 420 in `raw.bookings__extras` for day 1. A later run with day 3 leaves 567 bookings.
- `exercises/stage7/dlt_merge.py`: upsert a batch of changes. Done means 540 rows after day 1 and the day 2 changes, with booking 401 `cancelled`. The same changes again still give 540.

Write your code, save, and press `v` to check.

Press `n` and do the exercise.
