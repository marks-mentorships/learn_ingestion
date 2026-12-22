import pytest

from source.api import load_day
from source.warehouse import read_state
from checks.conftest import call, load_exercise

module = load_exercise("stage5.one_transaction")
FIRST, SECOND = load_day(1), load_day(2)[500:]


def snapshot(conn):
    try:
        return conn.execute("SELECT count(*) FROM bookings").fetchone()[0], read_state(conn, "bookings")
    except Exception:
        pass
    pytest.fail("The connection is stuck in a failed transaction. Call ROLLBACK when something fails.")


def prepare(conn):
    call(module.load_batch, conn, FIRST, "2020-01-10T23:59:30Z")
    return conn


def test_saves_rows_and_state(conn):
    table = prepare(conn)
    assert snapshot(table) == (500, "2020-01-10T23:59:30Z"), "Both the 500 rows and the watermark should be saved."
    call(module.load_batch, table, SECOND, "2020-01-11T22:20:00Z")
    assert snapshot(table) == (540, "2020-01-11T22:20:00Z"), "A second batch should add 40 rows and move the watermark."


def test_state_fails_so_rows_are_undone(conn):
    table = prepare(conn)
    with pytest.raises(Exception):
        call(module.load_batch, table, SECOND, None)  # cursor_value is NOT NULL
        pytest.fail("Saving the state failed, but load_batch hid the error. Raise it again after ROLLBACK.")
    assert snapshot(table) == (500, "2020-01-10T23:59:30Z"), "Saving the state failed, but the new rows stayed. Put both in one transaction."


def test_rows_fail_so_state_is_undone(conn):
    table = prepare(conn)
    with pytest.raises(Exception):
        call(module.load_batch, table, [{**SECOND[0], "amount": "n/a"}], "2020-01-11T22:20:00Z")
        pytest.fail("The rows failed to load, but load_batch hid the error. Raise it again after ROLLBACK.")
    assert snapshot(table) == (500, "2020-01-10T23:59:30Z"), "The rows failed, but the watermark moved. Those rows would be lost."
