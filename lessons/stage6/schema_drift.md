# When the shape changes

It is 13 January. Tuan ships a new version of the app. Nobody tells An. Her pipeline runs as it did yesterday, but the 20 new bookings, 571 to 590, do not look like the old ones.

**Schema drift** means the source changes its shape: a field is added, removed or renamed, or its type changes. API day 4 has this new shape.

![Booking 570 and booking 571 as two field lists. Lines join the equal field names, a blue arrow leads from nights to night_count, and the new field channel is highlighted.](../../images/stage6/schema_drift/01_two_shapes.png)

## Four kinds of drift

| Kind | On day 4 | What a load by column name does |
| --- | --- | --- |
| Added | `channel` | Ignores it. You lose data and see no error. |
| Removed | `nights` is gone | Fills the column with NULL. No error. |
| Renamed | `nights` is now `night_count` | Removed and added at once: NULL in the old column, new value lost. |
| Type changed | `amount` is `"2250000"` or `"n/a"` | Converts the first one quietly. Stops on the second. |

The quiet changes are the dangerous ones. An error gets fixed the same morning. A column that fills with NULL can stay wrong for weeks.

## See it happen

`insert_bookings` from `source/warehouse.py` takes only the columns it knows: `row.get(c)` for each one. A new field is never read, and a missing field becomes NULL.

Run this in the course folder. It loads the 567 old bookings into a database in memory, then the 20 new ones. Nothing is saved on disk.

```bash
python - <<'EOF'
from source.api import load_day
from source.warehouse import connect, create_bookings_table, insert_bookings

conn = connect(":memory:")
create_bookings_table(conn, "raw_bookings")
insert_bookings(conn, "raw_bookings", load_day(3))      # 567 old bookings

new = load_day(4)[-20:]                                 # 20 new ones: 571 to 590
try:
    insert_bookings(conn, "raw_bookings", new)
except Exception as error:
    print(str(error).splitlines()[0])

conn.sql("""
    SELECT id, nights, amount
    FROM raw_bookings
    WHERE id >= 569
    ORDER BY id
""").show()
EOF
```

```text
Conversion Error: Could not convert string 'n/a' to INT64
┌───────┬────────┬─────────┐
│  id   │ nights │ amount  │
│ int64 │ int64  │  int64  │
├───────┼────────┼─────────┤
│   569 │      1 │  530000 │
│   570 │      4 │ 1680000 │
│   571 │   NULL │ 2950000 │
│   572 │   NULL │ 1200000 │
│   573 │   NULL │ 2570000 │
│   574 │   NULL │ 1810000 │
│   575 │   NULL │ 2250000 │
│   576 │   NULL │ 2170000 │
└───────┴────────┴─────────┘
```

Read the result closely:

- Every new row in the table has NULL in `nights`. `channel` is nowhere.
- Booking 575 sent `amount` as the text `"2250000"`. DuckDB turned it into a number and said nothing.
- Booking 577 sent `"n/a"`. That stopped the load.
- Rows 571 to 576 stayed in the table. There was no transaction around the insert, so you now have half a batch.

A query on such a table still gives an answer. `avg` skips NULL, so the average stay silently leaves the new bookings out.

## Compare before you load

Write down the shape you expect, then compare each row with it. Tell someone when they differ.

The keys of a dict work like a set, so `-` gives the names that are only on one side. `isinstance(value, kind)` says whether a value has a type.

```bash
python - <<'EOF'
from source.api import load_day

rows = {row["id"]: row for row in load_day(4)}
old, new = rows[570], rows[571]
print(sorted(new.keys() - old.keys()))
print(sorted(old.keys() - new.keys()))
for i in (570, 575):
    amount = rows[i]["amount"]
    print(i, repr(amount), isinstance(amount, int))
EOF
```

```text
['channel', 'night_count']
['nights']
570 1680000 True
575 '2250000' False
```

An empty value, `None`, is not a new type. It only says that this row has no value. Skip it when you compare types.

## Make room for a new column

`DESCRIBE <table>` returns one row per column, with the name first. `ALTER TABLE ... ADD COLUMN` adds a column. Rows that are already there get NULL, because nobody knows what their value was.

```bash
python - <<'EOF'
from source.api import load_day
from source.warehouse import connect, create_bookings_table, insert_bookings

conn = connect(":memory:")
create_bookings_table(conn, "raw_bookings")
insert_bookings(conn, "raw_bookings", load_day(1))      # 500 bookings

conn.execute('ALTER TABLE raw_bookings ADD COLUMN "channel" VARCHAR')
conn.sql("SELECT column_name, column_type FROM (DESCRIBE raw_bookings)").show()
conn.sql("SELECT id, nights, channel FROM raw_bookings WHERE id = 44").show()
EOF
```

```text
┌─────────────┬─────────────┐
│ column_name │ column_type │
│   varchar   │   varchar   │
├─────────────┼─────────────┤
│ id          │ BIGINT      │
│ user_id     │ BIGINT      │
│ listing_id  │ BIGINT      │
│ status      │ VARCHAR     │
│ nights      │ BIGINT      │
│ amount      │ BIGINT      │
│ created_at  │ TIMESTAMP   │
│ updated_at  │ TIMESTAMP   │
│ channel     │ VARCHAR     │
└─────────────┴─────────────┘

┌───────┬────────┬─────────┐
│  id   │ nights │ channel │
│ int64 │ int64  │ varchar │
├───────┼────────┼─────────┤
│    44 │      2 │ NULL    │
└───────┴────────┴─────────┘
```

- The double quotes around `"channel"` let a column name hold a space, such as `"guest note"`.
- A field name comes from the source, so treat it with care. Quotes are enough for this course. They do not protect against a name that itself holds a quote.
- Adding a column that is already there fails. `ADD COLUMN IF NOT EXISTS` skips it instead, so it is safe to run again.
- A column needs a type. In the exercise you pick it from the Python value: `int` becomes `BIGINT`, `str` becomes `VARCHAR`.
- `contact` and `extras` are nested, so they have no simple type. The exercise check leaves them out of the row it gives you.

## A renamed field

Do not rename the old column, and do not throw the new one away. Keep both in the raw table, as the source sent them. Join them in the **staging** step, so everyone downstream sees one column.

`coalesce(a, b)` returns the first value that is not NULL. It also works for a default.

```bash
python - <<'EOF'
import duckdb
duckdb.sql("""
    SELECT coalesce(NULL, 2) AS a, coalesce(5, NULL) AS b, coalesce(NULL, 'unknown') AS c
""").show()
EOF
```

```text
┌───────┬───────┬─────────┐
│   a   │   b   │    c    │
│ int32 │ int32 │ varchar │
├───────┼───────┼─────────┤
│     2 │     5 │ unknown │
└───────┴───────┴─────────┘
```

A **view** is a saved query that you read like a table. `CREATE OR REPLACE VIEW name AS SELECT ...` makes it, or replaces the one with that name.

## Common mistakes

- Trusting a load because it did not fail. Check for new fields and for NULLs.
- Turning a set straight into a list. A set has no fixed order. Use `sorted(...)`.
- Calling `None` a type change.
- Adding a column without quotes around its name.
- Reading only `night_count` in staging. The 567 old rows then have no nights.

Press `n` and do the exercise.
