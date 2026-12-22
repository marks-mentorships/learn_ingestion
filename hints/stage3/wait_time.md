## Hint 1

Deal with `retry_after` first. If it is there, nothing else matters.

## Hint 2

Doubling is a power of two: attempt 1 is 2 to the power 0. `min(a, b)` keeps a value under a limit.

## Hint 3

```python
if retry_after is not None:
    return float(retry_after)
return min(base * 2 ** (attempt - 1), cap)
```
