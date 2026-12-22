# Write it, or use a tool

You have written a pipeline by hand, and again with dlt. At work, the first question is which way to go.

## Four options

![A scale from more control and more work to less work and more cost: your own script, a library such as dlt, a platform you host such as Airbyte, and a paid service such as Fivetran.](../../images/stage8/choosing_a_tool/01_control_and_cost.png)

A **connector** is ready code that reads one kind of source.

- **Your own script.** You control every line. You also repair every line.
- **A library** such as dlt. You still write Python and run it yourself. It handles much of the loading, state and schema work.
- **A platform you host**, such as Airbyte. It has many connectors and a screen to set them up. You run the servers. (Airbyte also sells a version that it hosts for you.)
- **A paid service** such as Fivetran. The company runs the connectors. You pay for it.

## Questions that decide

- Is there a connector for this source?
- How many sources do you have?
- Who repairs it when it fails at night?
- What does it cost, in money and in hours?
- How unusual is the API? Odd paging or odd rules often need your own code.

## What stays your job

No tool knows your data. With every option you still decide:

- which column is the **key**
- which column is the **cursor field**
- what happens to **deleted** rows
- what to do on **schema drift**
- which **checks** run after a load

## Three short cases

| Case | A good choice | Why |
| --- | --- | --- |
| One partner sends a sheet every month | your own script | One small file. A platform is more to run than the problem. |
| The booking API of this course | dlt, or your own script | It is your company's own API. You built both ways. |
| Twelve well-known SaaS tools and one analyst | a paid service | Nobody has time to write and repair twelve connectors. |

## Say it in an interview

Learn these seven words with a booking for each:

- **cursor**: `updated_at` shows that booking 401 changed. The API also has a page cursor, `next_cursor`, which is a different thing.
- **watermark**: the newest `updated_at` loaded. Booking 501 has the same time as bookings 498, 499 and 500, so a tie at the watermark matters.
- **state**: the saved watermark. It lives in the warehouse and moves in the same transaction as the rows.
- **idempotent**: run day 3 twice and booking 44 is still one row.
- **late data**: bookings 121 and 122 arrive with a time before the watermark.
- **schema drift**: booking 571 arrives with `night_count` and `channel`.
- **backfill**: load old days again in windows, such as the 500 bookings of day 1.

## An extra: day 4

Day 4 changes the shape of the data. Start the API with `python -m source.api --day 4` and run your final pipeline after days 1 to 3. It stops:

```
_duckdb.ConversionException: Conversion Error: Could not convert string 'n/a' to INT64
```

The transaction is rolled back, so the table and the watermark are as before. The exit code is 1.

To get past it, you need two changes before the upsert. First, set bad rows aside with your `split_rows` from stage 6. Second, handle the renamed field:

```python
from exercises.stage6.quarantine_rows import split_rows

rows, bad = split_rows(rows)
for item in bad:
    print("quarantined", item["row"]["id"], item["reason"])
rows = [{**r, "nights": r.get("nights", r.get("night_count"))} for r in rows]
```

Put the import at the top of the file and the rest right after `fetch_bookings`. Then run it again:

```
quarantined 577 amount is not a number: 'n/a'
quarantined 583 listing_id is empty
quarantined 588 amount is not a number: 'n/a'
{'fetched': 24, 'total': 587, 'deleted': 3}
```

The reasons are the texts your own `split_rows` writes, so yours can differ.

Without the second change there is no error, but every new booking gets an empty `nights`. That is why drift needs a check. The new `channel` field is still not stored. Printed rows are also gone once the lookback passes them, so a real pipeline writes them to a quarantine table.

## Where to go next

The next course is data modeling. It starts from raw tables like the ones you can now build, and shapes them for analysis.

## Common mistakes

- Picking a tool before you know the source.
- Thinking a tool takes away the need for checks.
- Forgetting the cost of running a platform yourself.

Press `n` to move on.
