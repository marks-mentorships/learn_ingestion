# Requests, answers and status codes

In stage 0 you asked the booking API with `curl`. Now An asks it from Python. A pipeline has to notice a bad answer without you watching.

## A request and an answer

![An sends GET /v2/bookings?limit=1 with an Authorization header to the booking API. The answer comes back as 200 OK, circled, followed by a data list.](../../images/stage2/http_requests/01_request_and_answer.png)

A **request** has four parts:

- **Method:** what you want to do. `GET` means "give me".
- **Address:** `http://127.0.0.1:8765/v2/bookings`.
- **Query parameters:** options after the `?`, such as `limit=1`. `&` separates two of them.
- **Headers:** extra lines about the request, such as who is asking.

An **answer** has three parts: a **status code** (a number that says how it went), headers, and a **body** (here, JSON).

| Code | Meaning |
|---|---|
| 200 | it worked |
| 400 | your request is wrong, for example `page=0` |
| 401 | the key is missing or wrong |
| 404 | there is nothing at this path |
| 429 | you ask too often, so slow down |
| 500 | the server broke |
| 503 | the server cannot answer right now |

Codes that start with 4 mean the problem is in the request. Codes that start with 5 mean the problem is on the server.

## Try it

Start the API in one terminal and leave it running.

```bash
python -m source.api
```

In another terminal, ask a `/v2` path without a key. `-i` prints the status line and the headers.

```bash
curl -i http://127.0.0.1:8765/v2/bookings
```

```text
HTTP/1.1 401 Unauthorized
Server: BaseHTTP/0.6 Python/3.14.7
Date: Tue, 22 Dec 2026 13:20:26 GMT
Content-Type: application/json
Content-Length: 37

{"error": "missing or wrong API key"}
```

Now send the key with `-H`, which adds a header. Keep the quotes around the address. Without them, the shell reads `?` and `&` as its own symbols.

```bash
curl -i -H "Authorization: Bearer learn-key" "http://127.0.0.1:8765/v2/bookings?limit=1"
```

The status line is now `HTTP/1.1 200 OK`. The body holds one booking in `data`, and a `next_cursor` that you will meet in the next lesson. Your `Server` and `Date` lines will differ.

## The same from Python

**requests** is a Python library for HTTP. Save this as `try_request.py` and run `python try_request.py`.

```python
import requests

response = requests.get("http://127.0.0.1:8765/bookings", params={"page": 1, "per_page": 2}, timeout=10)
print(response.url)
print(response.status_code)
body = response.json()
print(body["total"], body["total_pages"], [row["id"] for row in body["data"]])
```

```text
http://127.0.0.1:8765/bookings?page=1&per_page=2
200
500 250 [500, 499]
```

- `params=` builds the `?page=1&per_page=2` part for you.
- `timeout=10` gives up when the server is silent for 10 seconds. requests has no timeout of its own, so without it your pipeline can wait forever. It is not a limit on the total time of a download.
- `response.status_code` is the number from the table.
- `response.json()` turns the body into Python dicts and lists. The bookings are under `data`.

The `/bookings` path needs no key. The `/v2` paths do.

## A bad answer does not stop your code

requests does **not** raise an error on 401 or 500. It hands you the answer, and your code goes on.

```python
response = requests.get("http://127.0.0.1:8765/v2/bookings", timeout=10)
print(response.status_code, response.json())
print(response.json().get("data", []))
```

```text
401 {'error': 'missing or wrong API key'}
[]
```

The last line looks like "there are no bookings". It really means "you were not let in". Call `raise_for_status()` before you read the body. It raises `requests.HTTPError` for every 4xx and 5xx code.

```python
response.raise_for_status()
```

```text
requests.exceptions.HTTPError: 401 Client Error: Unauthorized for url: http://127.0.0.1:8765/v2/bookings
```

## Keys

An **API key** is a password for a program. Send it in the `Authorization` header. The booking API wants the word `Bearer`, a space, then the key.

Do not write a real key in your code. Code goes into git, and git remembers it. Put the key in an **environment variable**: a named value that your terminal hands to the programs it starts.

```bash
export BOOKINGS_API_KEY=learn-key
```

`export` lasts only in that terminal window. A new window needs it again. `learn-key` is a practice key, so you will also see it written out in this course.

In Python, `os.environ` holds the variables. `get` returns `None` when a variable is missing, so you can say what is wrong. With requests, `headers=` takes a dict.

```python
import os

token = os.environ.get("MY_TOKEN")
if token is None:
    raise SystemExit("MY_TOKEN is not set")   # stop here, so nothing is sent
```

Then put it in a header.

```python
requests.get(address, headers={"Some-Header": f"value {token}"}, timeout=10)
```

## Common mistakes

- No `timeout=`. The run hangs and nobody knows why.
- No `raise_for_status()`. A refused request looks like an empty source.
- Returning the whole body when you want the list under `data`.
- Writing the key in the file.
- Running `export` in one terminal and your script in another.
- Forgetting to start the API. requests then raises `ConnectionError`.

Press `n` and do the exercise.
