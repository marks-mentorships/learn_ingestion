## Hint 1

A `MERGE` has three parts: how to match, what to do with a match, and what to do without one.

## Hint 2

A condition can follow the word `MATCHED`, as `WHEN MATCHED AND <condition> THEN UPDATE SET ...`. Use it so that an older row does not overwrite a newer one. The same time must still count as not older.

## Hint 3

```sql
MERGE INTO bookings AS t
USING new_bookings AS s
ON t.id = s.id
WHEN MATCHED AND s.updated_at >= t.updated_at THEN
    UPDATE SET status = s.status, amount = s.amount, updated_at = s.updated_at
WHEN NOT MATCHED THEN
    INSERT (id, status, amount, updated_at) VALUES (s.id, s.status, s.amount, s.updated_at)
```
