## Hint 1

Check for the empty list before anything else. Then think about which bookings are true and which are false for `is_deleted`.

## Hint 2

One `UPDATE` can set true and false at once: `is_deleted = <condition>`. Get the ids into DuckDB with `unnest(?::BIGINT[])`.

## Hint 3

```python
if not source_ids:
    raise ValueError("The source returned no ids.")
conn.execute(
    "UPDATE bookings SET is_deleted = id NOT IN (SELECT unnest(?::BIGINT[]))",
    [source_ids],
)
return conn.execute("SELECT count(*) FROM bookings WHERE is_deleted").fetchone()[0]
```
