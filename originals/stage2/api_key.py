"""Exercise: send an API key without writing it in your code.

Paths under /v2 need the header   Authorization: Bearer <key>
The key is in the environment variable BOOKINGS_API_KEY.

TASK 1: write auth_headers().
- Return {"Authorization": "Bearer <key>"} with the key from the environment.
- If the variable is missing, raise RuntimeError with a message that names BOOKINGS_API_KEY.

TASK 2: write count_bookings(base_url).
- GET {base_url}/v2/bookings/ids with those headers. The answer is {"ids": [...]}.
- Return how many ids there are.
"""

import os

import requests


def auth_headers() -> dict:
    # TODO: read the key and build the header
    raise NotImplementedError


def count_bookings(base_url: str) -> int:
    # TODO: call the API with auth_headers() and count the ids
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    print(count_bookings("http://127.0.0.1:8765"), "bookings")
