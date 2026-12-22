## Hint 1

Build it in the order of the task, bookings before ids, and run it by hand with the API on `--day 1`. Every part is an exercise you have done, and the helpers cover most of it.

## Hint 2

`since` is None on the first run, else the watermark minus `timedelta(hours=3)`. Raise `ValueError` if the list of ids is empty. `ALTER TABLE bookings ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT false` is safe to repeat. Use `try/finally` to close the connection.

## Hint 3

Inside the transaction, then COMMIT. On error, ROLLBACK and `raise`.

```python
upsert_bookings(conn, "bookings", rows)
conn.execute("ALTER TABLE bookings ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT false")
conn.execute("UPDATE bookings SET is_deleted = NOT list_contains(?::BIGINT[], id)", [ids])
if rows:
    write_state(conn, "bookings", max(r["updated_at"] for r in rows))
```
