"""Exercise: fetch one page of bookings with Python.

TASK: write fetch_page(base_url, page, per_page).
- GET {base_url}/bookings with the query parameters page and per_page.
- Set a timeout of 10 seconds.
- Raise an error when the API answers with 4xx or 5xx.
- Return the list of bookings: the "data" part of the JSON answer.
"""

import requests


def fetch_page(base_url: str, page: int = 1, per_page: int = 50) -> list[dict]:
    # TODO: send the request, check the status, return the rows
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    for row in fetch_page("http://127.0.0.1:8765", per_page=3):
        print(row)
