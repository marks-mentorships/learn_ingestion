# Describe the API, control the shape

So far An has written the requests herself. dlt can also read a description of an API and send the requests. It can also refuse data that does not fit.

## A REST source

`rest_api_source(config)` takes a dictionary with two parts:

- `client`: how to reach the API. The address, the key and the paginator.
- `resources`: what to read. The path, the query parameters, where the rows are, and the incremental cursor.

This example reads the old page-number path, `/bookings`, which needs no key. Save it as `work/pages.py`, start the API with `python -m source.api`, and run `python -m work.pages` in another tab.

```python
import dlt
from dlt.sources.rest_api import rest_api_source

config = {
    "client": {
        "base_url": "http://127.0.0.1:8765",
        "paginator": {"type": "page_number", "base_page": 1, "total_path": "total_pages"},
    },
    "resources": [
        {"name": "bookings", "endpoint": {"path": "bookings", "params": {"per_page": 100}, "data_selector": "data"}},
    ],
}

pipeline = dlt.pipeline(
    pipeline_name="demo_pages",
    destination=dlt.destinations.duckdb("work/demo_pages.duckdb"),
    dataset_name="raw",
    pipelines_dir="work/pipelines",
)
pipeline.run(rest_api_source(config), write_disposition="replace")
print(pipeline.last_trace.last_normalize_info.row_counts["bookings"])
```

```text
500
```

A **paginator** tells dlt how to get the next page. `data_selector` is the field of the answer that holds the rows.

`/v2/bookings` is different. It needs a key, and it uses a page cursor. These are the settings for that:

| Setting | Meaning |
| --- | --- |
| `"auth": {"type": "bearer", "token": ...}` | Sends `Authorization: Bearer ...` |
| `"paginator": {"type": "cursor", ...}` | Follows a page cursor |
| `cursor_path` in `paginator` | The field of the answer that holds the next page cursor |
| `cursor_param` in `paginator` | The query parameter that sends it back |
| `"incremental": {"cursor_path": ..., "initial_value": ...}` | Here `cursor_path` is the cursor field of each row, `updated_at`. `initial_value` is the start of the first run |
| `"{incremental.start_value}"` in `params` | Puts the saved value into the request |

dlt uses the name `cursor_path` twice. In `paginator` it leads to the page cursor. In `incremental` it names the cursor field, as in `dlt.sources.incremental("updated_at")`.

![Four parts of the config, auth, paginator, data_selector and incremental, each pointing at the part of the request or the answer that it describes.](../../images/stage7/dlt_sources_and_contracts/01_config_to_api.png)

This replaces your page loop, your retries and your state. dlt's HTTP client retries `429` and every `5xx` status, up to 5 attempts in total, and it waits as long as `Retry-After` says (at most 5 minutes).

dlt can often guess the paginator and the data field. Write them down anyway. A guess can change when the answer changes.

## What happens to a surprising value

On day 4 the app changes shape. Booking 575 has `amount` as the text `"2250000"`. Booking 577 has `"n/a"`. Both use `night_count` instead of `nights`. Save this as `work/demo.py` and run `python -m work.demo`.

```python
import dlt
from source.api import load_day

rows = [r for r in load_day(4) if r["id"] in (575, 577)]

pipeline = dlt.pipeline(
    pipeline_name="demo",
    destination=dlt.destinations.duckdb("work/demo.duckdb"),
    dataset_name="raw",
    pipelines_dir="work/pipelines",
)
pipeline.run(load_day(3), table_name="bookings")
pipeline.run(rows, table_name="bookings")
```

```bash
python -m source.warehouse --db work/demo.duckdb "SELECT id, amount, amount__v_text, night_count, nights FROM raw.bookings WHERE id IN (575, 577) ORDER BY id"
```

```text
┌───────┬─────────┬────────────────┬─────────────┬────────┐
│  id   │ amount  │ amount__v_text │ night_count │ nights │
│ int64 │  int64  │    varchar     │    int64    │ int64  │
├───────┼─────────┼────────────────┼─────────────┼────────┤
│   575 │ 2250000 │ NULL           │           5 │   NULL │
│   577 │    NULL │ n/a            │           3 │   NULL │
└───────┴─────────┴────────────────┴─────────────┴────────┘
```

Nothing failed. `"2250000"` became a number. `"n/a"` went into a new column, `amount__v_text`, and `amount` is empty. The renamed field got its own column. Nobody was told.

## Schema contracts

A **schema contract** says what may change. Pass `schema_contract` to `pipeline.run`. It has three parts:

- `tables`: new tables
- `columns`: new columns
- `data_type`: values that do not fit the type of their column

Each part takes one of these values:

| Value | Effect |
| --- | --- |
| `evolve` (the default) | Accept the change |
| `freeze` | Stop the load with an error |
| `discard_row` | Skip the whole row |
| `discard_value` | Keep the row, drop the value |

To try `freeze`, save a copy as `work/frozen.py`. Name the pipeline `demo_frozen` and the database `work/demo_frozen.duckdb`. Add `schema_contract={"data_type": "freeze"}` to the last `pipeline.run`. Now the same two rows stop the load. The error holds this sentence:

```text
Can't add variant column `amount__v_text` for table `bookings` because `data_types` are frozen.
```

The load is all or nothing. Booking 575 is not loaded either.

## A stopped load stays pending

The stopped data stays in the pipeline folder as a **pending package**. The next run tries it again and ignores your new data. Remove it with this command, and answer `y`:

```bash
dlt pipeline --pipelines-dir work/pipelines demo_frozen abort-packages
```

```text
Found pipeline demo_frozen in work/pipelines
Extracted packages to delete: 1797945933.2596118

After aborting, local pipeline state and schemas will be restored to the point at which the oldest aborted package started.
Proceed? [y/N]: y
Done. Packages aborted, local state and schemas restored to the point before the aborted load.
```

`demo_frozen` is the name of the pipeline that stopped. Use your pipeline's name. The error message leaves out `--pipelines-dir`, and you need it here. Your number will be different.

## Common mistakes

- Trusting the defaults. `evolve` accepts changes without a word.
- Freezing `columns` when you only mean to stop bad values. A new field then stops the load.
- Running again after a stopped load without `abort-packages`.
- Leaving out `auth`. The API answers `401`.

## Your turn

Two exercises use this page. Each task is at the top of its file.

- `exercises/stage7/rest_api_bookings.py`: finish the config. Done means 500 rows from 5 requests, then 540 rows after a day 2 run that asks only for changes.
- `exercises/stage7/dlt_contract.py`: set the contract. Done means booking 571 loads with `channel` = `app`, and booking 577 stops the load.

Write your code, save, and press `v` to check.

Press `n` and do the exercise.
