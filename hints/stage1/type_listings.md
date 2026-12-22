## Hint 1

Write one line per column in the `SELECT`. Only two columns need work: `listing_id` and `commission_pct`.

## Hint 2

First turn the comma into a point with `replace(commission_pct, ',', '.')`. Then cast. `CAST` would stop at `n/a`.

## Hint 3

Use these two lines in your `SELECT`, keep the other three columns as they are, and create `stg_listings` from `raw_listings`.

```sql
CAST(listing_id AS INTEGER) AS listing_id,
TRY_CAST(replace(commission_pct, ',', '.') AS DECIMAL(5, 2)) AS commission_pct
```
