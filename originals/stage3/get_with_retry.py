"""Exercise: a request that survives a bad moment.

wait_seconds() is written for you.

TASK: write get_json(url, params, max_attempts, sleep).
- GET the url with the params and a timeout of 10 seconds.
- Status in RETRY_STATUS: wait, then try again. Pass the Retry-After header to wait_seconds.
- requests.ConnectionError or requests.Timeout: wait, then try again.
- Any other 4xx or 5xx: raise at once with raise_for_status().
- After max_attempts tries: raise the last error. Do not wait after the last try.
- Success: return the JSON body.
Always wait with sleep(...), not time.sleep(...). The checker passes in a fake one.
"""

import time

import requests

RETRY_STATUS = {429, 500, 502, 503, 504}


def wait_seconds(attempt, retry_after=None):
    return float(retry_after) if retry_after is not None else min(2.0 ** (attempt - 1), 30.0)


def get_json(url: str, params: dict | None = None, max_attempts: int = 5, sleep=time.sleep) -> dict:
    # TODO: try up to max_attempts times
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api --flaky
    for page in range(1, 11):
        body = get_json("http://127.0.0.1:8765/bookings", {"page": page})
        print("page", page, "ok,", len(body["data"]), "rows")
