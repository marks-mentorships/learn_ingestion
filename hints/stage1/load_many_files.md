## Hint 1

One `read_json` can read many files when the path has a `*` in it.

## Hint 2

With `filename = true` you get one more column, `filename`. Rename it. `now()` gives the time of the load.

## Hint 3

```sql
SELECT payment_id, booking_id, amount, filename AS source_file, now() AS loaded_at
FROM read_json('data/files/payments_*.jsonl', format = 'newline_delimited', filename = true)
```

Put `CREATE OR REPLACE TABLE raw_payments AS` in front.
