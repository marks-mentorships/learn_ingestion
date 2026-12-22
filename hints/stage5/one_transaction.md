## Hint 1

The two helpers stay as they are. Your work is what goes around them.

## Hint 2

Start with `BEGIN`. Use `try` and `except Exception`. `COMMIT` is the last line of `try`. The `except` block undoes the work and passes the error on.

## Hint 3

```python
conn.execute("BEGIN")
try:
    upsert_bookings(conn, "bookings", rows)
    write_state(conn, "bookings", watermark)
    conn.execute("COMMIT")
except Exception:
    conn.execute("ROLLBACK")
    raise
```
