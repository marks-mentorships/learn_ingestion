from itertools import islice

from source.api import API_KEY
from checks.conftest import call, load_exercise

module = load_exercise("stage2.cursor_pages")


def test_yields_every_booking_once(api):
    ids = [r["id"] for r in call(module.iter_bookings, api().url, API_KEY)]
    assert (len(ids), len(set(ids))) == (500, 500), f"Got {len(ids)} rows and {len(set(ids))} different ids, expected 500 of each."


def test_follows_next_cursor(api):
    server = api()
    list(call(module.iter_bookings, server.url, API_KEY))
    cursors = [r["params"].get("cursor") for r in server.requests]
    assert len(cursors) == 5, f"500 bookings with limit=100 is 5 requests. You sent {len(cursors)}."
    assert cursors[0] is None and len(set(cursors)) == 5, "Send no cursor first, then the next_cursor of each answer."


def test_fetches_pages_only_when_needed(api):
    server = api()
    first = list(islice(call(module.iter_bookings, server.url, API_KEY), 10))
    assert len(first) == 10 and len(server.requests) == 1, "Reading 10 rows should need 1 request. Use yield instead of building a list."


def test_uses_the_limit(api):
    server = api()
    list(call(module.iter_bookings, server.url, API_KEY, limit=50))
    assert len(server.requests) == 10, f"500 bookings with limit=50 is 10 requests. You sent {len(server.requests)}. Send the limit you were given."
