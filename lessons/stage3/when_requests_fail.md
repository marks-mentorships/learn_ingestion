# When a request fails

An runs the pipeline every day. One day Tuan's API is busy, and a request comes back without rows. The pipeline must decide: try again, or stop?

## Two kinds of failure

A **temporary failure** can go away by itself. The same request can work a moment later.

| What you get | Meaning |
| --- | --- |
| 429 | you sent too many requests |
| 500, 502, 503, 504 | the server, or something in front of it, has a problem |
| a timeout | no answer came in time |
| a lost connection | the network dropped, or nothing is listening |

A **mistake in your request** does not go away. Sending it again gives the same answer.

| Status | Meaning | What to do |
| --- | --- | --- |
| 400 | a parameter is wrong, such as `page=x` | fix the request |
| 401 | the key is missing or wrong | fix the key |
| 403 | the key is fine, but you may not read this | ask for access |
| 404 | the path does not exist | fix the address |

**Retry** means sending the same request again. Retry temporary failures. Do not retry mistakes: you only add load, and you find out about the bug later.

## Rate limits

A **rate limit** is the number of requests an API accepts in a period. Above it, the API answers **429 Too Many Requests**. It means "slow down". If you send again at once, you stay above the limit.

## See it happen

Start the API in a new tab (**Mac:** Cmd + T, **WSL:** Ctrl + Shift + D). Run `cd ~/learn_ingestion` and `source .venv/bin/activate` first.

```bash
python -m source.api --flaky
```

`--flaky` makes every 4th request fail with 503, and every 7th with 429. The API counts requests from the moment it starts. So start it fresh, or your numbers will differ.

In another tab, run this line seven times. Press the up arrow to repeat it.

```bash
curl -s -o /dev/null -w "%{http_code}\n" "http://127.0.0.1:8765/bookings?per_page=1"
```

```
200
200
200
503
200
200
429
```

- `-s` hides the progress bar.
- `-o /dev/null` throws the body away.
- `-w "%{http_code}\n"` prints only the status code.
- The quotes around the address matter. Without them, the shell reads `?` as a file pattern.

Request 4 failed and request 5 worked. Nothing changed in the command.

`curl -i` shows the headers too. To see the headers of a 429, stop the API with **Ctrl + C** and start it again. Run the status line six times. Then run this once:

```bash
curl -i "http://127.0.0.1:8765/bookings?per_page=1"
```

The answer starts like this. Your `Date` and `Server` lines will differ.

```
HTTP/1.1 429 Too Many Requests
Server: BaseHTTP/0.6 Python/3.14.7
Date: Tue, 22 Dec 2026 13:20:36 GMT
Content-Type: application/json
Content-Length: 26
Retry-After: 1

{"error": "simulated 429"}
```

Press **Ctrl + C** in the API tab to stop it.

## Backoff: wait longer each time

**Backoff** means waiting before the next try, longer after each failure. **Exponential backoff** doubles the wait: 1, 2, 4, 8 seconds.

![A time line. A request gets 503, the client waits 1 second, the next request gets 503, the client waits 2 seconds, and the third request gets 200.](../../images/stage3/when_requests_fail/01_growing_waits.png)

Doubling grows fast. The tenth wait would be 512 seconds. So set a **cap**, the longest wait you allow. With a cap of 30 the waits are 1, 2, 4, 8, 16, 30, 30.

In Python, `**` is "to the power of", and `min` keeps a number under a limit:

```bash
python -c "print([min(2 ** (n - 1), 30) for n in range(1, 8)])"
```

```
[1, 2, 4, 8, 16, 30, 30]
```

## Retry-After: the server says how long

A **header** is a named line of information sent with the answer. The `Retry-After` header says when to come back. It holds a number of seconds or a date. This course uses seconds.

If the server sends it, use that number. It knows its own limit better than your formula does, even when the number is above your cap.

Headers are text. You get `"7"`, not `7`, so convert it with `float(...)`.

## Jitter

A hundred clients get a 503 at the same second. All wait 1 second. All come back together, and the server fails again.

**Jitter** is a random part added to the wait, such as `wait + random.uniform(0, 1)`. It spreads the clients out. The exercises leave it out, so that the check can predict your waits.

## Give up loudly

Stop after a few tries, and raise an error. A pipeline that retries forever never finishes. A pipeline that gives up silently loads nothing, and Linh reads an old number as today's.

## Common mistakes

- Retrying every status from 400 up. A 401 will not fix itself.
- Retrying only `status >= 500`. That misses 429.
- Waiting the same short time after each failure.
- Applying your cap to `Retry-After`. The server asked for that long.
- Ignoring the error after the last try, and returning an empty list.

The next two exercises cover this page: which status to retry (`should_retry`) and how long to wait (`wait_time`).

Press `n` and do the exercise.
