from checks.conftest import call, load_exercise

module = load_exercise("stage4.incremental_load")


def test_first_run_takes_everything(api, conn):
    server = api()
    assert call(module.incremental_load, conn, server.url) == 500, "The first run should fetch all 500 bookings."
    assert "updated_since" not in server.requests[0]["params"], "There is no state yet, so ask with since=None."


def test_second_run_takes_only_changes(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    before = len(server.requests)
    server.set_day(2)
    fetched = call(module.incremental_load, conn, server.url)
    assert server.requests[before]["params"].get("updated_since") == "2020-01-10T23:59:30Z", "Pass the saved cursor as since."
    assert fetched == 68, f"The second run fetched {fetched} rows, expected 68."


def test_row_with_the_same_second_is_not_lost(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    server.set_day(2)
    call(module.incremental_load, conn, server.url)
    n = conn.execute("SELECT count(*) FROM raw_bookings_log WHERE id = 501").fetchone()[0]
    assert n == 1, "Booking 501 is missing. It has the same updated_at as the saved cursor. Do not add a second to it."


def test_run_with_nothing_new(api, conn):
    server = api(day=2)
    call(module.incremental_load, conn, server.url)
    assert call(module.incremental_load, conn, server.url) == 1, "Nothing changed, so only the row at the cursor comes back."
