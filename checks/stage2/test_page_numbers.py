import requests

from checks.conftest import call, load_exercise

module = load_exercise("stage2.page_numbers")


def test_fetches_every_booking(api):
    rows = call(module.fetch_all, api().url)
    assert isinstance(rows, list), "Return a list of bookings."
    assert (len(rows), len({r["id"] for r in rows})) == (500, 500), f"Got {len(rows)} rows, expected 500 different bookings."


def test_last_page_that_is_not_full(api):
    server = api()
    rows = call(module.fetch_all, server.url, per_page=60)
    assert len(rows) == 500, f"With per_page=60 the last page has 20 rows. Got {len(rows)} rows in total, expected 500."
    assert {r["params"].get("per_page") for r in server.requests} == {"60"}, "Send the per_page you were given, not a fixed number."


def test_stops_after_the_last_page(api):
    server = api()
    call(module.fetch_all, server.url)
    assert len(server.requests) <= 11, f"There are 10 pages, but you sent {len(server.requests)} requests."


def test_keeps_timeout_and_status_check(api, timeouts):
    server = api(faults={2: (500, {})})
    error = None
    try:
        call(module.fetch_all, server.url)
    except Exception as e:
        error = e
    assert isinstance(error, requests.HTTPError), "Page 2 answered 500. Call raise_for_status() on every answer, before you read the body."
    assert None not in timeouts, "Pass timeout=10 to every request."
