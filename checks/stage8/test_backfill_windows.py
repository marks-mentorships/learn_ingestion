from datetime import date

from source.client import fetch_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage8.backfill_windows")


def test_splits_the_range():
    got = call(module.windows, date(2020, 1, 1), date(2020, 1, 7), 3)
    want = [("2020-01-01T00:00:00Z", "2020-01-04T00:00:00Z"), ("2020-01-04T00:00:00Z", "2020-01-07T00:00:00Z")]
    assert got == want, f"Got {got}. Each window starts where the one before it ends."


def test_last_window_is_cut():
    got = call(module.windows, date(2020, 1, 1), date(2020, 1, 6), 4)
    assert got and got[-1] == ("2020-01-05T00:00:00Z", "2020-01-06T00:00:00Z"), "The last window must stop at end, not after it."


def test_empty_range():
    assert call(module.windows, date(2020, 1, 1), date(2020, 1, 1), 3) == [], "Nothing between start and end: return an empty list."


def test_every_booking_once(api):
    url = api().url
    ids = [r["id"] for since, until in call(module.windows, date(2019, 12, 30), date(2020, 1, 11), 4)
           for r in fetch_bookings(url, since=since, until=until)]
    assert (len(ids), len(set(ids))) == (500, 500), f"The windows gave {len(ids)} rows and {len(set(ids))} ids, expected 500 of each."
