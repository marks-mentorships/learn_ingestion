# A client that keeps going

You can now decide whether to retry and how long to wait. This page puts both around a real request. First by hand, then with the library.

## The loop

Every retrying client does the same four things: send, check the answer, wait, send again.

![A loop: send, check, wait, then send again. Two arrows leave the loop from check: a 200 returns the body, and the last try or a 400 raises the error.](../../images/stage3/polite_clients/01_retry_loop.png)

In Python it is a `for` loop with a limit:

```python
for attempt in range(1, max_attempts + 1):
    # send the request
    # worth another try, and tries left? wait, then "continue"
    # anything else: raise the error or return the body
```

- `attempt` counts from 1, which is what your wait formula expects.
- `continue` jumps to the next attempt.
- `response.raise_for_status()` raises `requests.HTTPError` for any 4xx or 5xx, and does nothing for 200.
- `response.headers.get("Retry-After")` gives the header text, or `None` if the server did not send it.

## Lost connections have no status code

A dropped connection gives you no answer at all. So there is no status to check. `requests.get` raises an exception instead:

- `requests.ConnectionError`: the connection failed or broke.
- `requests.Timeout`: no answer came within your `timeout`.

Catch both with `try` and `except`, then treat them like a 503. Always pass `timeout=`. Without it, `requests` can wait forever.

## Do not wait after the last try

With `max_attempts=4` there are 4 requests and only 3 waits. A wait after the fourth request delays the error and helps nobody. After the last try, raise the last error.

## Pass `sleep` in

```python
def get_json(url, params=None, max_attempts=5, sleep=time.sleep):
```

Inside, call `sleep(...)`, not `time.sleep(...)`. Normal runs really wait. A test passes its own function, waits for nothing, and records what you asked for:

```python
waits = []
get_json(url, sleep=waits.append)
```

## The result

Here is what `get_with_retry` does. After you finish that exercise, start a fresh `python -m source.api --flaky` in one tab. Then run this in another:

```bash
python -m exercises.stage3.get_with_retry
```

```
page 1 ok, 50 rows
page 2 ok, 50 rows
page 3 ok, 50 rows
page 4 ok, 50 rows
page 5 ok, 50 rows
page 6 ok, 50 rows
page 7 ok, 50 rows
page 8 ok, 50 rows
page 9 ok, 50 rows
page 10 ok, 50 rows
```

It takes about 6 seconds. Ten pages needed 15 requests, because five failed:

| Request | Page | Answer | Wait |
| --- | --- | --- | --- |
| 4 | 4 | 503 | 1 s |
| 7 | 6 | 429, `Retry-After: 1` | 1 s |
| 8 | 6 | 503, second failure in a row | 2 s |
| 12 | 9 | 503 | 1 s |
| 14 | 10 | 429, `Retry-After: 1` | 1 s |

## The library way

`requests` can retry for you. A **Session** is an object that keeps settings and connections across requests. A plain `requests.Session()` does not retry. You give it a rule in three steps:

1. Make a `Retry` object. It comes from `urllib3`, the library that `requests` is built on. It holds the rule.
2. Put it in an `HTTPAdapter`, the part that sends requests: `HTTPAdapter(max_retries=retry)`.
3. **Mount** the adapter: `session.mount("http://", adapter)`. It is then used for every address that starts with that text. Mount one for `"https://"` too.

| `Retry` setting | Meaning |
| --- | --- |
| `total=5` | up to 5 retries, so up to 6 requests |
| `status_forcelist=[...]` | the status codes to retry |
| `backoff_factor=0.5` | how fast the waits grow |
| `allowed_methods=["GET"]` | the methods it may repeat |

Note the difference: `max_attempts=5` in your loop means 5 requests. `total=5` means 6.

With `backoff_factor=0.5` the waits after failures in a row are 0, 1, 2, 4 and 8 seconds. The first retry goes at once. If the answer has a `Retry-After` header, the session waits that long instead.

After you finish `session_retry`, start a fresh `python -m source.api --flaky` and run:

```bash
python -m exercises.stage3.session_retry
```

```
page 1 200
page 2 200
page 3 200
page 4 200
page 5 200
page 6 200
page 7 200
page 8 200
page 9 200
page 10 200
```

It takes about 3 seconds, because some first retries do not wait.

When the session gives up on a status code, it raises `requests.exceptions.RetryError`, not `HTTPError`. A 400 or 404 is not in the list, so the session returns that answer to you. Call `raise_for_status()` yourself.

## Retry only GET

A GET only reads. Sending it twice changes nothing. A POST usually creates something. If Tuan's app gets "book this room" and the answer is lost on the way back, a retry can book the room twice.

## A finished client

`source/client.py` holds a finished client. Exercises from stage 4 on use it, so they work even if you skip these. It contains much of the answer to `get_with_retry`. Write your own first.

## Common mistakes

- Calling `time.sleep` inside the function. The check cannot see your waits.
- Waiting after the last try.
- Catching only status codes, and forgetting lost connections and timeouts.
- Forgetting `timeout=` on a session request. Retry settings do not add one.
- Mounting the adapter on `"https://"` only. The course API uses `http://`.

Press `n` and do the exercise.
