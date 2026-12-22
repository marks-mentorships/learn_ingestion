import requests

from checks.conftest import call, load_exercise

module = load_exercise("stage2.get_one_page")


def test_returns_the_rows_of_the_page(api):
    server = api()
    rows = call(module.fetch_page, server.url, page=2, per_page=20)
    assert isinstance(rows, list), "Return the list under \"data\", not the whole body."
    assert [r["id"] for r in rows] == list(range(480, 460, -1)), "Page 2 with per_page=20 should be bookings 480 down to 461."


def test_sends_the_parameters(api):
    server = api()
    call(module.fetch_page, server.url, page=3, per_page=10)
    assert server.requests[0]["params"] == {"page": "3", "per_page": "10"}, "Send page and per_page with params=."


def test_sets_a_timeout(api, timeouts):
    call(module.fetch_page, api().url)
    assert timeouts and None not in timeouts, "Pass timeout=10. Without it, requests can wait forever."


def test_errors_are_raised(api):
    error = None
    try:
        call(module.fetch_page, api(faults={1: (500, {})}).url)
    except Exception as e:
        error = e
    assert isinstance(error, requests.HTTPError), "The API answered 500. Call response.raise_for_status() before you read the body."
