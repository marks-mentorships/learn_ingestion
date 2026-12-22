## Hint 1

Write a `for` loop over the attempts. Inside it there are three endings: return, raise, or wait and `continue`.

## Hint 2

Wait only if the status is in `RETRY_STATUS` and `attempt < max_attempts`. In every other case call `raise_for_status()` and return the body: that covers success, our own mistakes and the last failed try.

## Hint 3

Inside the loop:

```python
try:
    response = requests.get(url, params=params, timeout=10)
except (requests.ConnectionError, requests.Timeout):
    if attempt == max_attempts:
        raise
    sleep(wait_seconds(attempt))
    continue
if response.status_code in RETRY_STATUS and attempt < max_attempts:
    sleep(wait_seconds(attempt, response.headers.get("Retry-After")))
    continue
```

After these lines, two more remain: the one that raises for 4xx and 5xx, and the one that returns the body (Hint 2).
