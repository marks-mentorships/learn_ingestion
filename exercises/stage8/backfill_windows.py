"""Exercise: cut a long backfill into windows.

The API returns bookings with updated_since <= updated_at < updated_until. The start is
included and the end is not, so windows that touch have no gap and no overlap.

TASK: write windows(start, end, days). start and end are dates.
- Return a list of (since, until) pairs that cover start up to end, `days` days each.
- The last window stops at end, even if it is shorter.
- Write each border as text: "2020-01-01T00:00:00Z".
"""

from datetime import date, timedelta


def windows(start: date, end: date, days: int) -> list[tuple[str, str]]:
    # TODO
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    from source.client import fetch_bookings

    for since, until in windows(date(2019, 12, 30), date(2020, 1, 11), 4):
        print(since, until, len(fetch_bookings("http://127.0.0.1:8765", since, until)), "bookings")
