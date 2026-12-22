## Hint 1

Leave `raw_bookings` alone until the new table is complete.

## Hint 2

A failed run can leave rows behind in `raw_bookings_new`. Drop that table first, then create it with the helper.

## Hint 3

After the insert:

```python
conn.execute("BEGIN")
conn.execute("DROP TABLE IF EXISTS raw_bookings")
conn.execute("ALTER TABLE raw_bookings_new RENAME TO raw_bookings")
conn.execute("COMMIT")
```
