## Hint 1

Three steps: create the table, insert the rows, count them. `conn.execute(sql)` runs one statement.

## Hint 2

`conn.executemany("INSERT INTO raw_bookings VALUES (?, ?, ?, ?)", values)` inserts a list of lists. Build that list from the dicts, in the order of the columns. DuckDB turns the text `2020-01-04T09:30:00Z` into a TIMESTAMP by itself.

## Hint 3

Create the table only if it is missing, build the values, and return the count:

```python
conn.execute("CREATE TABLE IF NOT EXISTS raw_bookings (id INTEGER, user_id INTEGER, listing_id INTEGER, created_at TIMESTAMP)")

values = [[r["id"], r["user_id"], r["listing_id"], r["created_at"]] for r in rows]

return conn.execute("SELECT count(*) FROM raw_bookings").fetchone()[0]
```
