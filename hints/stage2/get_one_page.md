## Hint 1

Four steps: send, check, read the JSON, pick the rows out of it.

## Hint 2

`requests.get(address, params={...}, timeout=10)` builds the `?page=...` part for you. `response.raise_for_status()` raises on 4xx and 5xx.

## Hint 3

```python
response = requests.get(f"{base_url}/bookings", params={"page": page, "per_page": per_page}, timeout=10)
response.raise_for_status()
return response.json()["data"]
```
