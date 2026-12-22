## Hint 1

In every row one of the two columns, `nights` or `night_count`, has a value and the other is NULL.

## Hint 2

`coalesce(a, b)` returns the first value that is not NULL.

## Hint 3

```sql
CREATE OR REPLACE VIEW stg_bookings AS
SELECT
    id,
    coalesce(night_count, nights) AS nights,
    coalesce(channel, 'unknown') AS channel
FROM raw_bookings
```
