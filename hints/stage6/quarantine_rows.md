## Hint 1

For each row ask two questions, and `continue` after the first problem.

## Hint 2

`int("450000")` works and `int("n/a")` raises `ValueError`. Use that to decide.

## Hint 3

Inside the loop, first send a row whose `row["listing_id"]` is None to `bad`, with a reason that names `listing_id`, and `continue`. Then:

```python
try:
    amount = int(row["amount"])
except (TypeError, ValueError):
    bad.append({"row": row, "reason": "amount is not a number"})
    continue
good.append({**row, "amount": amount})
```
