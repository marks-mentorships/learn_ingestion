import duckdb
import pytest

from source.warehouse import read_state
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
    assert server.requests[before]["params"].get("updated_since") == "2020-01-10T23:59:30Z", "Pass the saved watermark as since."
    assert fetched == 68, f"The second run fetched {fetched} rows, expected 68."


def test_row_with_the_same_second_is_not_lost(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    server.set_day(2)
    call(module.incremental_load, conn, server.url)
    n = conn.execute("SELECT count(*) FROM raw_bookings_log WHERE id = 501").fetchone()[0]
    assert n == 1, "Booking 501 is missing. It has the same updated_at as the saved watermark. Do not add a second to it."
    total = conn.execute("SELECT count(*) FROM raw_bookings_log").fetchone()[0]
    assert total == 568, f"The log has {total} rows, expected 500 + 68. Append to it, and never empty it."


def test_run_with_nothing_new(api, conn):
    server = api(day=2)
    call(module.incremental_load, conn, server.url)
    assert call(module.incremental_load, conn, server.url) == 1, "Nothing changed, so only the row on the watermark comes back."


def test_failed_insert_does_not_move_the_watermark(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    server.set_day(4)  # two amounts are "n/a", so the insert fails
    with pytest.raises(duckdb.Error):
        call(module.incremental_load, conn, server.url)
        pytest.fail("The insert failed, but your function hid the error. Let it go up.")
    assert read_state(conn, "bookings") == "2020-01-10T23:59:30Z", "The insert failed, but the watermark moved. Save the state after the insert."


def test_no_rows_at_all(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    server.rows = []
    failed = False
    try:
        got = call(module.incremental_load, conn, server.url)
    except (TypeError, ValueError, IndexError):
        failed = True
    assert not failed, "No rows came back and your code failed. Take the largest updated_at only if there are rows."
    assert got == 0 and read_state(conn, "bookings") == "2020-01-10T23:59:30Z", "No rows came back: return 0 and leave the watermark alone."
