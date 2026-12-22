## Hint 1

The `DELETE` and the `INSERT` belong together. If the file is missing, the `DELETE` must be undone.

## Hint 2

`read_json(?, format = 'newline_delimited')` takes the path as a parameter, and `CAST(? AS DATE)` turns the day into a date. Put the work in `try`, and `ROLLBACK` in `except`. Return the count for that day after the `COMMIT`.

## Hint 3

```python
conn.execute("BEGIN")
try:
    conn.execute("DELETE FROM raw_payments WHERE paid_on = CAST(? AS DATE)", [day])
    conn.execute(
        """
        INSERT INTO raw_payments (payment_id, booking_id, amount, paid_on)
        SELECT payment_id, booking_id, amount, CAST(? AS DATE)
        FROM read_json(?, format = 'newline_delimited')
        """,
        [day, path],
    )
    conn.execute("COMMIT")
except Exception:
    conn.execute("ROLLBACK")
    raise
```

Then return the result of a `SELECT count(*)` with the same `WHERE` as the `DELETE`.
