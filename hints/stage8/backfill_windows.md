## Hint 1

The end of one window is the start of the next one.

## Hint 2

Loop `while start < end`. The window ends at `start + timedelta(days=days)`, or at `end` if that comes first.

## Hint 3

```python
stop = min(start + timedelta(days=days), end)
out.append((f"{start}T00:00:00Z", f"{stop}T00:00:00Z"))
start = stop
```
