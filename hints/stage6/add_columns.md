## Hint 1

First list the columns the table has, then loop over the fields of the row.

## Hint 2

`{r[0] for r in conn.execute(f"DESCRIBE {table}").fetchall()}` is the set of column names. `type(value)` is the key into `SQL_TYPES`.

## Hint 3

For each name that is not in that set, run this, then add `name` to the list you return:

```python
conn.execute(f'ALTER TABLE {table} ADD COLUMN "{name}" {SQL_TYPES[type(value)]}')
```
