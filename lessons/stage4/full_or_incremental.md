# All of it, or only the changes

Linh asks for yesterday's bookings every morning. An must copy the bookings into the warehouse again each day. She can copy all of them, or only the ones that changed.

## Full load

A **full load** fetches everything and replaces the table.

- It is simple. There is nothing to remember between runs.
- It repairs itself. If yesterday's load was wrong, today's load overwrites it.
- It sees deletes. A booking that is gone from the source is gone from your table.

On day 3, Tuan's app has deleted booking 77. An runs this query after each full load:

```bash
python -m source.warehouse "SELECT count(*) AS bookings, count(*) FILTER (WHERE id = 77) AS booking_77 FROM raw_bookings"
```

After the load on day 3:

```text
┌──────────┬────────────┐
│ bookings │ booking_77 │
│  int64   │   int64    │
├──────────┼────────────┤
│      567 │          0 │
└──────────┴────────────┘
```

On day 1 the same query shows 500 and 1. On day 2 it shows 540 and 1.

## The price

A full load grows with the table. Say the app has 100 million bookings and gets 10,000 new ones a day. A full load moves 10,000 times more rows than changed.

## Incremental load

An **incremental load** fetches only what is new or changed since the last run.

![Two trucks on day 2. The full load truck carries 540 rows and replaces the table. The incremental truck carries 68 rows and adds to the table.](../../images/stage4/full_or_incremental/01_two_trucks.png)

On day 2 of this course's source, a full load moves 540 rows and takes 6 requests of up to 100 rows. An incremental load moves 68 rows in 1 request. Those 68 rows cover the 65 bookings that are new or changed (40 new, 25 changed). The other 3 you already had. The next lesson explains why they come again.

It is cheap, but it costs you something else:

- You must remember where you stopped.
- You must handle updates. A changed booking arrives as one more row.
- You miss deletes. A deleted booking never shows up as a change.

## Which one?

A rule of thumb:

- **Small table: full load.** The 12 listings are a good example.
- **Large table: incremental load.** Bookings keep growing.

If you are not sure, start with a full load. Change it when it gets too slow or too expensive.

## Replace a table safely

The easy way to replace a table is to delete the old rows and insert the new ones. It is dangerous. If the load fails halfway, your table is empty or half full, and Linh's chart shows it.

Do this instead:

1. Fill a new table, `raw_bookings_new`.
2. When all rows are in, swap the tables.

A **transaction** is a group of statements that take effect together. `BEGIN` starts it and `COMMIT` makes it final. A query sees either the old table or the new one.

```python
conn.execute("BEGIN")
conn.execute("DROP TABLE IF EXISTS raw_bookings")
conn.execute("ALTER TABLE raw_bookings_new RENAME TO raw_bookings")
conn.execute("COMMIT")
```

- `DROP TABLE IF EXISTS` removes the old table. On the first run there is none, and that is fine.
- `ALTER TABLE ... RENAME TO` gives the new table the old name.

If the load fails before the swap, `raw_bookings` is untouched. Yesterday's data is still there.

## Leftovers

A failed load can leave rows in `raw_bookings_new`. Here 50 good rows go in, and then row 51 has `"n/a"` as its amount:

```text
Conversion Error: Could not convert string 'n/a' to INT64
```

The insert stops, but the 50 good rows stay in `raw_bookings_new`. If the next run adds 500 rows to that table, you get 550. So drop `raw_bookings_new` first, every time, and create it again.

## Your helpers

`source/warehouse.py` has two functions you need:

- `create_bookings_table(conn, "name")` creates an empty table for bookings, if it is missing.
- `insert_bookings(conn, "name", rows)` appends the rows.

The exercises from this stage on use `source/client.py` to call the API. Its `fetch_bookings(base_url)` returns every booking as a list. These two files also contain answers to some exercises. That is on purpose, so you can go on if you skipped one.

## Run it yourself

Start the API in the second tab, in `~/learn_ingestion` with the environment active. If that tab is not open yet:

**Mac:** press Cmd + T.

**WSL:** press Ctrl + Shift + D.

Then run:

```bash
python -m source.api --day 1
```

After you finish the exercise, run it in the tab for your own commands:

```bash
python -m exercises.stage4.full_refresh
```

```text
500 rows in raw_bookings
```

Stop the API with Ctrl + C. Start it with `--day 3` and run again: the line says `567 rows in raw_bookings`.

## Common mistakes

- Deleting from `raw_bookings` before the new rows are all there.
- Appending to `raw_bookings` instead of replacing it. A second run doubles the rows.
- Keeping old rows in `raw_bookings_new` from a failed run.
- Trusting an empty answer. A source that returns no rows gives you an empty table.

Press `n` and do the exercise.
