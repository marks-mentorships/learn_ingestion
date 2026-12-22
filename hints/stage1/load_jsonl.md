## Hint 1

`read_json` works like `read_csv`. Look at the file first, then name the columns you need:

```bash
python -m source.warehouse "SELECT * FROM read_json('data/files/payments_2020-01-10.jsonl') LIMIT 3"
```

## Hint 2

`method` is one column with fields inside. Reach them with a dot: `method.type`. Rename with `AS method_type`.

## Hint 3

Use these lines, after the first three columns of the file:

```sql
method.type AS method_type,
method.last4 AS card_last4,
paid_at AT TIME ZONE 'UTC' AS paid_at
FROM read_json('data/files/payments_2020-01-10.jsonl', format = 'newline_delimited')
```
