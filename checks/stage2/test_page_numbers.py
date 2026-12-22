from checks.conftest import call, load_exercise

module = load_exercise("stage2.page_numbers")


def test_fetches_every_booking(api):
    rows = call(module.fetch_all, api().url)
    assert isinstance(rows, list), "Return a list of bookings."
    assert (len(rows), len({r["id"] for r in rows})) == (500, 500), f"Got {len(rows)} rows, expected 500 different bookings."


def test_last_page_that_is_not_full(api):
    rows = call(module.fetch_all, api().url, per_page=60)
    assert len(rows) == 500, f"With per_page=60 the last page has 20 rows. Got {len(rows)} rows in total, expected 500."


def test_stops_after_the_last_page(api):
    server = api()
    call(module.fetch_all, server.url)
    assert len(server.requests) <= 11, f"There are 10 pages, but you sent {len(server.requests)} requests."
