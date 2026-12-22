"""A finished client for the booking API: the pieces you build in stages 2 and 3, put together.

From stage 4 on, exercises import it, so they work even if you skipped an earlier one.
"""

import os
import time

import requests

RETRY_STATUS = {429, 500, 502, 503, 504}


def get_json(url: str, params: dict | None = None, max_attempts: int = 5, sleep=time.sleep) -> dict:
    """GET with the API key, a timeout and retries. Raises when it gives up."""
    headers = {"Authorization": f"Bearer {os.environ.get('BOOKINGS_API_KEY', 'learn-key')}"}
    for attempt in range(1, max_attempts + 1):
        retry_after = None
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)
        except (requests.ConnectionError, requests.Timeout):
            if attempt == max_attempts:
                raise
        else:
            if response.status_code not in RETRY_STATUS or attempt == max_attempts:
                break
            retry_after = response.headers.get("Retry-After")
        sleep(float(retry_after) if retry_after else min(2.0 ** (attempt - 1), 30.0))
    response.raise_for_status()
    return response.json()


def fetch_bookings(base_url: str, since: str | None = None, until: str | None = None, sleep=time.sleep) -> list[dict]:
    """Every booking with since <= updated_at < until, oldest change first. None means no limit."""
    params = {"limit": 100}
    if since:
        params["updated_since"] = since
    if until:
        params["updated_until"] = until
    rows = []
    while True:
        body = get_json(f"{base_url}/v2/bookings", params, sleep=sleep)
        rows += body["data"]
        if not body["next_cursor"]:
            return rows
        params["cursor"] = body["next_cursor"]


def fetch_ids(base_url: str, sleep=time.sleep) -> list[int]:
    """The id of every booking that exists in the source now."""
    return get_json(f"{base_url}/v2/bookings/ids", sleep=sleep)["ids"]
