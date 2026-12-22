import duckdb
import pytest

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage4.full_refresh")


def ids(conn):
    return [r[0] for r in conn.execute("SELECT id FROM raw_bookings ORDER BY id").fetchall()]


def broken_rows():
    yield from load_day(3)[:100]
    raise ConnectionError("the API stopped answering")


def test_first_load(conn):
    assert call(module.full_refresh, conn, load_day(1)) == 500, "Return the number of rows in raw_bookings: 500."
    assert len(ids(conn)) == 500, "raw_bookings should hold the 500 bookings of day 1."


def test_second_load_replaces_the_first(conn):
    call(module.full_refresh, conn, load_day(1))
    call(module.full_refresh, conn, load_day(3))
    now = ids(conn)
    assert len(now) == len(set(now)), "The second load added to the first. A full refresh replaces everything."
    assert len(now) == 567 and 77 not in now, "After day 3 there should be 567 bookings, without the deleted booking 77."


def test_failed_load_keeps_the_old_table(conn):
    call(module.full_refresh, conn, load_day(1))
    with pytest.raises(ConnectionError):
        call(module.full_refresh, conn, broken_rows())
    assert len(ids(conn)) == 500, "The new load failed halfway and the old rows are gone. Fill a new table first, then swap."


def test_works_again_after_a_failure(conn):
    rows = load_day(1)
    with pytest.raises(duckdb.Error):
        call(module.full_refresh, conn, rows[:50] + [{**rows[50], "amount": "n/a"}])
    assert call(module.full_refresh, conn, load_day(1)) == 500, "A load after a failed one should give 500 rows. Start with an empty new table."
