import time

import requests

RETRY_STATUS = {429, 500, 502, 503, 504}


def wait_seconds(attempt, retry_after=None):
    return float(retry_after) if retry_after is not None else min(2.0 ** (attempt - 1), 30.0)


def get_json(url: str, params: dict | None = None, max_attempts: int = 5, sleep=time.sleep) -> dict:
    for attempt in range(1, max_attempts + 1):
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
        response.raise_for_status()
        return response.json()
