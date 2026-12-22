from source.client import fetch_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage5.lookback_window")


def test_goes_back():
    assert call(module.since_with_lookback, "2020-01-11T22:20:00Z") == "2020-01-11T19:20:00Z", "Three hours before 22:20 is 19:20, in the same format."


def test_goes_back_over_midnight():
    assert call(module.since_with_lookback, "2020-01-01T01:00:00Z", hours=2) == "2019-12-31T23:00:00Z", "Use datetime and timedelta so the date changes too."


def test_first_run_has_no_window():
    assert call(module.since_with_lookback, None) is None, "Without a watermark, return None."


def test_catches_the_late_rows(api):
    since = call(module.since_with_lookback, "2020-01-11T22:20:00Z")
    got = {r["id"] for r in fetch_bookings(api(day=3).url, since=since)}
    assert {121, 122} <= got, "Bookings 121 and 122 changed before the watermark but appeared late. The window should catch both."
