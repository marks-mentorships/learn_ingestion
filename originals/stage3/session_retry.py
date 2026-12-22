"""Exercise: let the library retry.

requests can retry by itself with a Retry policy from urllib3, its own dependency.

TASK: write make_session().
- Build a Retry with total=5, backoff_factor=0.5, status_forcelist of 429, 500, 502, 503
  and 504, and allowed_methods of only GET.
- Create a requests.Session and mount an HTTPAdapter with that policy
  on both "http://" and "https://".
- Return the session.
"""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry


def make_session() -> requests.Session:
    # TODO
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api --flaky
    session = make_session()
    for page in range(1, 11):
        answer = session.get("http://127.0.0.1:8765/bookings", params={"page": page}, timeout=10)
        print("page", page, answer.status_code)
