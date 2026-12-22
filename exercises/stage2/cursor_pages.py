"""Exercise: follow a cursor.

GET {base_url}/v2/bookings?limit=100 answers with
    {"data": [...], "next_cursor": "MjAyMC0w..."}
Send that value back as cursor=... to get the next page. On the last page next_cursor is null.

TASK: write iter_bookings(base_url, api_key, limit) as a generator.
- Send the header Authorization: Bearer <api_key>.
- Yield one booking at a time.
- Fetch the next page only when the rows of this page are used up.
- Stop when next_cursor is None.
"""

import requests


def iter_bookings(base_url: str, api_key: str, limit: int = 100):
    # TODO: fetch a page, yield its rows, follow next_cursor
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    print(sum(1 for _ in iter_bookings("http://127.0.0.1:8765", "learn-key")), "bookings")
