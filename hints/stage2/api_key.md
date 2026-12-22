## Hint 1

`os.environ.get("NAME")` returns the value, or None when the variable is missing.

## Hint 2

Check for a missing key first and raise. Then build the header with an f-string: the word Bearer, a space, the key.

## Hint 3

```python
# task 1
if not key:
    raise RuntimeError("Set BOOKINGS_API_KEY before you run this.")
return {"Authorization": f"Bearer {key}"}

# task 2: pass headers=auth_headers() to requests.get, then
return len(response.json()["ids"])
```
