## Hint 1

`SELECT * FROM read_csv('path')` reads a file like a table. Options go inside the brackets after the path.

## Hint 2

You need three options: `delim` for the separator, `header` for the first line, and `all_varchar` to keep every column as text.

## Hint 3

```sql
CREATE OR REPLACE TABLE raw_listings AS
SELECT *
FROM read_csv('data/files/listings.csv', delim = ';', header = true, all_varchar = true);
```
