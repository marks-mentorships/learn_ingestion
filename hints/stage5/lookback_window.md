## Hint 1

Text cannot be subtracted. Turn it into a `datetime`, subtract, and turn it back. Handle the first run before that.

## Hint 2

`datetime.strptime(text, FORMAT)` reads the text, `timedelta(hours=hours)` is the distance, and `.strftime(FORMAT)` writes it.

## Hint 3

```python
if watermark is None:
    return None
return (datetime.strptime(watermark, FORMAT) - timedelta(hours=hours)).strftime(FORMAT)
```
