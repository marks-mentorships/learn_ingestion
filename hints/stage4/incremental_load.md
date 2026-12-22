## Hint 1

The task lists the steps in order. Each one is a single call to a helper.

## Hint 2

`read_state(conn, "bookings")` gives `None` on the first run, and `fetch_bookings(base_url, since=None)` fetches everything. You need no special case.

## Hint 3

```python
rows = fetch_bookings(base_url, since=read_state(conn, "bookings"))
create_bookings_table(conn, "raw_bookings_log")
insert_bookings(conn, "raw_bookings_log", rows)
if rows:
    write_state(conn, "bookings", max(r["updated_at"] for r in rows))
return len(rows)
```
