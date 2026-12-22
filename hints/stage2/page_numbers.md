## Hint 1

Keep a `page` variable. After each answer, decide: was this the last page?

## Hint 2

Each answer has `total_pages`. Add the rows first, then compare, then add 1 to `page`.

## Hint 3

```python
# inside while True, after the request
rows += body["data"]
if page >= body["total_pages"]:
    return rows
page += 1
```
