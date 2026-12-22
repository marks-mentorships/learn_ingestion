"""Exercise: fetch every page.

GET {base_url}/bookings?page=1&per_page=50 answers with
    {"data": [...], "page": 1, "per_page": 50, "total": 500, "total_pages": 10}

TASK: write fetch_all(base_url, per_page).
- Ask for page 1, then page 2, and so on, until you have the last page.
- Return all bookings in one list.
- Keep the timeout and raise_for_status() from the last exercises.
"""

import requests


def fetch_all(base_url: str, per_page: int = 50) -> list[dict]:
    rows = []
    # TODO: loop over the pages, add each page to rows, stop after the last one
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    rows = fetch_all("http://127.0.0.1:8765")
    print(len(rows), "rows,", len({r["id"] for r in rows}), "different bookings")
