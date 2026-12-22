## Hint 1

One query can deliver all four numbers. The rest is plain Python.

## Hint 2

`count(*)`, `count(DISTINCT id)`, `count(*) FILTER (WHERE listing_id IS NULL)` and `max(updated_at)`. On an empty table `max` gives None.

## Hint 3

Freshness is one `if`. For `unique_id`, compare `count(DISTINCT id)` with `count(*)`.

```python
if newest is None or now - newest > timedelta(hours=max_age_hours):
    failed.append("fresh")
```
