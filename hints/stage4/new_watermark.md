## Hint 1

There are four cases: rows or no rows, previous or no previous.

## Hint 2

`max(values, default=None)` does not fail on an empty list. Handle the `None` cases before you compare.

## Hint 3

```python
newest = max((row["updated_at"] for row in rows), default=None)
if newest is None:
    return previous
if previous is None:
    return newest
return max(newest, previous)
```
