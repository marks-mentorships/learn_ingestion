# A pipeline that runs without you

Linh wants yesterday's bookings every morning. An does not want to run the script by hand every morning. So the script has to run alone, and tell someone when it goes wrong.

## The scheduler

A **scheduler** starts your script at set times. cron is a small one that comes with Unix systems. Airflow is a bigger one that also tracks each run.

A finished program leaves a number behind, the **exit code**. 0 means success. Python gives 1 when an exception is not caught. See it in your terminal:

```bash
python -c "pass"; echo $?
python -c "raise ValueError('boom')" 2>/dev/null; echo $?
```

```
0
1
```

- `$?` is the exit code of the last command.
- `2>/dev/null` hides the error text, so only the number shows.

Airflow marks a task as failed when the exit code says so. cron only starts the command and mails you what it prints, if mail is set up on that computer. Either way, **never swallow an error**. A `try` that only prints and carries on ends with exit code 0, and everyone thinks the load worked.

![Seven days of runs. The Wednesday run failed, so the watermark stays at Tuesday. The Thursday run reads it and loads Wednesday and Thursday.](../../images/stage8/running_in_production/01_missed_day.png)

A failed run is not a lost day. It saved no new watermark, so the next run starts from the old one.

## Check every load

A run can succeed and still load bad data. Check the table after each load:

| Name | Question |
| --- | --- |
| `row_count` | Does the table have as many rows as the source? |
| `unique_id` | Is every `id` there only once? |
| `listing_id_filled` | Is `listing_id` never empty? |
| `fresh` | Is the newest `updated_at` recent enough? |

**Freshness** is the age of the newest row. A pipeline that loads nothing new for three days raises no error. Freshness shows it, even when you have no source count to compare with.

One query can answer all four. `count(*) FILTER (WHERE ...)` counts only the rows that match. Here it runs on the warehouse that the final pipeline fills, after day 3. You can run it yourself once you have done `final_pipeline`:

```bash
python -m source.warehouse --db work/final.duckdb "SELECT count(*) AS total, count(DISTINCT id) AS ids, count(*) FILTER (WHERE listing_id IS NULL) AS no_listing, max(updated_at) AS newest FROM bookings WHERE NOT is_deleted"
```

```
┌───────┬───────┬────────────┬─────────────────────┐
│ total │  ids  │ no_listing │       newest        │
│ int64 │ int64 │   int64    │      timestamp      │
├───────┼───────┼────────────┼─────────────────────┤
│   567 │   567 │          0 │ 2020-01-12 22:00:00 │
└───────┴───────┴────────────┴─────────────────────┘
```

The source has 567 bookings on day 3. Note the `WHERE NOT is_deleted`. The table keeps 570 rows, because 3 deleted bookings stay in it with a mark. A row count must leave them out. The table in `load_checks` has no `is_deleted` column, so count all its rows there.

A good check **names what failed**. "Load bad" sends you searching. `["fresh"]` tells you where to look. In `load_checks` your function returns that list of names.

The course data is from January 2020. So the examples pass in a fixed `now`, such as `datetime(2020, 1, 13, 6, 0)`. With today's clock, every load would be stale. `now` has no time zone and means UTC, like the table.

## Write one line per run

When something looks wrong next week, you need to know what each run did. Log one line per run: when it started, how many rows it fetched, and the new watermark. For example:

```
start=2020-01-13T06:00:00Z fetched=56 watermark=2020-01-12T22:00:00Z
```

56 is what the day 3 run fetches after the day 2 run.

## Backfill in windows

A **backfill** loads an old period again, for example after you fix a bug. Do not ask for the whole period in one go. Cut it into **windows**. If one window fails, you repeat that window only.

The windows are **half-open**: the start is included and the end is not. The API works this way: `updated_since <= updated_at < updated_until`. So one window can end at the exact moment the next begins. No booking is missed, and none comes twice.

Run your `backfill_windows.py` against the API on day 1. In one tab:

```bash
python -m source.api
```

In a new tab (**Mac:** Cmd + T, **WSL:** Ctrl + Shift + D):

```bash
python -m exercises.stage8.backfill_windows
```

```
2019-12-30T00:00:00Z 2020-01-03T00:00:00Z 32 bookings
2020-01-03T00:00:00Z 2020-01-07T00:00:00Z 198 bookings
2020-01-07T00:00:00Z 2020-01-11T00:00:00Z 270 bookings
```

32 + 198 + 270 = 500, all the bookings of day 1.

## Run it twice, safely

Schedulers retry, and people press the button again. All of this is safe only if the load is **idempotent**: running it twice gives the same table as running it once. An upsert on `id` does that.

## The whole pipeline

`final_pipeline` puts the course together. The order matters:

1. Read the saved watermark.
2. Go back 3 hours from it. This lookback catches late rows, such as 121 and 122. [What the cursor does not see](../stage5/late_and_deleted_rows.html) shows how to calculate with such a time.
3. Fetch the changed bookings, **then** the list of ids. A booking made between the two calls is then in the ids but not yet in the rows. The next run picks it up. In the other order it would be in the rows and not in the ids, and you would mark it deleted.
4. Stop with a `ValueError` if the list of ids is empty. An empty list means a broken extract. Without this check, every booking would be marked deleted.
5. In one **transaction** (a group of changes that all happen or none do): upsert the rows, mark deleted bookings, save the new watermark.
6. Close the connection, also after an error. `try` and `finally` do that.

The table that `upsert_bookings` makes has no `is_deleted` column, so the pipeline must add it. `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` does that on the first run and changes nothing on the later ones.

`client.py` and `warehouse.py` hold ready helpers for fetching, upserting and state. Use them.

To try it, run the API with `--day 1`, then the pipeline. Stop the API with Ctrl + C, start it with `--day 2`, and run the pipeline again. Then do day 3, and day 3 once more.

```bash
python -m exercises.stage8.final_pipeline
```

These are the four outputs, in order:

```
{'fetched': 500, 'total': 500, 'deleted': 0}
{'fetched': 68, 'total': 540, 'deleted': 0}
{'fetched': 56, 'total': 570, 'deleted': 3}
{'fetched': 7, 'total': 570, 'deleted': 3}
```

The last run changes nothing. It fetches 7 rows again because of the lookback.

You get these numbers when `work/final.duckdb` is new. If you have tried runs before, delete that file first.

## Common mistakes

- Catching every error and printing it. The scheduler sees success.
- Counting deleted rows in the row count check.
- Using the real clock to check freshness on old data.
- Making both ends of a window included. Rows on the border come twice.
- Saving the watermark outside the transaction.
- Fetching the ids before the bookings.

Press `n` and do the exercise.
