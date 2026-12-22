## Hint 1

Three objects, one inside the other: a Retry goes into an HTTPAdapter, and the adapter is mounted on a Session.

## Hint 2

`session.mount("https://", adapter)` uses the adapter for every address that starts with that text. Do it for `http://` too.

## Hint 3

```python
retry = Retry(total=5, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET"])
adapter = HTTPAdapter(max_retries=retry)
```

Then mount `adapter` on a new Session for both prefixes and return the session.
