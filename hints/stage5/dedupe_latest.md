## Hint 1

Number the versions of each booking from newest to oldest, then keep number 1. Think about what happens when two versions have the same time.

## Hint 2

`row_number() OVER (PARTITION BY id ORDER BY ...)` does the numbering. You need two columns in `ORDER BY`. `QUALIFY` filters on a window function, like `HAVING` does for groups.

## Hint 3

```sql
CREATE OR REPLACE TABLE stg_bookings AS
SELECT *
FROM raw_bookings_log
QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC, batch_id DESC) = 1
```
