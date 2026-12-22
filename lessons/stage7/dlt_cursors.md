# dlt remembers the cursor

In stage 4, An saved the watermark in a table and read it before each run. dlt does that part for her.

## A resource

A **resource** is a function marked with `@dlt.resource` that yields rows. A function with `yield` is a **generator**: it hands out rows bit by bit.

To load only changes, add one argument to the resource:

```python
@dlt.resource(name="changes")
def changes(updated_at=dlt.sources.incremental("updated_at")):
    print("last_value:", updated_at.last_value)
    yield from fetch(updated_at.last_value)  # fetch() is your function
```

- `updated_at` is the **cursor field**, the column to watch.
- `updated_at.last_value` is the **watermark**: the largest value dlt has loaded.
- On the first run, `last_value` is `None`. If you pass `initial_value="..."`, it is that value instead.

dlt does not know your API. **You** send `last_value` to it, as `updated_since`. If you do not, dlt downloads everything and drops most of it. The table looks right and each run costs a full load.

![The incremental loop with four steps. dlt reads the state, loads and saves the state. You write the fetch step.](../../images/stage7/dlt_cursors/01_the_loop.png)

## What each run asks for

This is what the pipeline of the next exercise sends to the API, one run per day:

| Run | `updated_since` sent | Rows fetched | Rows loaded |
| --- | --- | --- | --- |
| day 1 | nothing | 500 | 500 |
| day 2 | `2020-01-10T23:59:30Z` | 68 | 65 |
| day 3 | `2020-01-11T22:20:00Z` | 46 | 45 |

The API includes the watermark itself. So the last rows of the previous run come back. dlt remembers them and drops them. On day 2 those are bookings 498, 499 and 500. Booking 501 has the same second but is new, so dlt loads it.

Run day 3 a second time with nothing new. The API sends 1 row and dlt loads 0.

## Where the state lives

The state is in two places:

- in the pipeline folder, under `pipelines_dir`
- in the table `raw._dlt_pipeline_state` in the warehouse

If you lose the folder, the next run reads the state back from the warehouse.

To look at it, run this after the first run of your exercise:

```bash
dlt pipeline --pipelines-dir work/pipelines bookings_incremental info -v
```

This is the part about the cursor:

```text
sources:
{
  "bookings_incremental": {
    "resources": {
      "bookings": {
        "incremental": {
          "updated_at": {
            "initial_value": null,
            "last_value": "2020-01-10T23:59:30Z",
            "unique_hashes": [
              "n1jO4aOkZ/lf",
              "j3194mUM3gnc",
              "wmoPJHxTMR2r"
            ],
            "start_value": null
          }
        }
      }
    }
  }
}
```

`unique_hashes` are short fingerprints of the three rows at the watermark. They can come in another order on your computer.

## Late rows and deleted rows

Bookings 121 and 122 were cancelled at 20:15 and 20:40 on day 2. The API shows this only on day 3. The watermark is already 22:20, so the run above misses them. Both stay `paid`.

`lag` is a **lookback**: it moves the start back. For a text time like this one, the unit is seconds.

```python
updated_at=dlt.sources.incremental("updated_at", lag=10800)  # 3 hours
```

With `lag=10800`, the day 2 run asks from `2020-01-10T20:59:30Z`. The day 3 run asks from `2020-01-11T19:20:00Z`, and 121 and 122 are now `cancelled`. It also loads all 56 rows it fetches. It does not drop the repeats, so you need `merge` to stop duplicates.

`lag` does not help with deleted rows. After day 3 the table has 570 rows. The source has 567. Booking 77 is still there, as in stage 5.

## Run your exercise

Start the API in its own tab:

```bash
python -m source.api --day 1
```

Then run `python -m exercises.stage7.dlt_incremental` in the tab for your own commands. Stop the API with **Ctrl + C**, start it with `--day 2`, and run the file again.

```bash
python -m source.warehouse --db work/dlt_incremental.duckdb "SELECT id, status, updated_at AT TIME ZONE 'UTC' AS updated_at FROM raw.bookings WHERE id IN (401, 501) ORDER BY id"
```

```text
┌───────┬───────────┬─────────────────────┐
│  id   │  status   │     updated_at      │
│ int64 │  varchar  │      timestamp      │
├───────┼───────────┼─────────────────────┤
│   401 │ cancelled │ 2020-01-11 01:00:00 │
│   501 │ paid      │ 2020-01-10 23:59:30 │
└───────┴───────────┴─────────────────────┘
```

dlt stores these times with a time zone. `AT TIME ZONE 'UTC'` shows them in UTC on every computer.

## Your turn

`exercises/stage7/dlt_incremental.py` uses this page. The task is at the top of the file. Done means:

- the first run loads 500 bookings
- on day 2, the first request sends `updated_since=2020-01-10T23:59:30Z`
- the table then has 540 rows with 540 different ids, and booking 501 once

Write your code, save, and press `v` to check.

## Common mistakes

- Declaring `dlt.sources.incremental` and not sending `last_value` to the API.
- Treating `last_value` as never empty. On the first run it is `None`.
- Leaving out `merge` and `primary_key`. A changed booking is then added a second time.
- Mixing up the API's `cursor` (the page cursor) with the cursor field `updated_at`.

Press `n` and do the exercise.
