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
        pytest.fail("`rows` raised an error, but full_refresh hid it. Let it go up.")
    assert len(ids(conn)) == 500, "The new load failed halfway and the old rows are gone. Fill a new table first, then swap."


class BreaksAtRename:
    """The connection, but the RENAME of the swap fails."""

    def __init__(self, conn):
        self.conn = conn

    def __getattr__(self, name):
        return getattr(self.conn, name)

    def execute(self, sql, *args):
        if "RENAME" in str(sql).upper():
            raise duckdb.Error("simulated failure")
        return self.conn.execute(sql, *args)


def test_swap_is_one_transaction(conn):
    call(module.full_refresh, conn, load_day(1))
    try:
        call(module.full_refresh, BreaksAtRename(conn), load_day(3))
    except duckdb.Error:
        pass
    try:
        conn.execute("ROLLBACK")
    except duckdb.Error:
        pass  # no open transaction
    found = conn.execute("SELECT count(*) FROM duckdb_tables() WHERE table_name = 'raw_bookings'").fetchone()[0]
    assert found == 1, "The swap stopped halfway and raw_bookings is gone. Put DROP and RENAME between BEGIN and COMMIT."


def test_works_again_after_a_failure(conn):
    rows = load_day(1)
    with pytest.raises(duckdb.Error):
        call(module.full_refresh, conn, rows[:50] + [{**rows[50], "amount": "n/a"}])
    assert call(module.full_refresh, conn, load_day(1)) == 500, "A load after a failed one should give 500 rows. Start with an empty new table."
