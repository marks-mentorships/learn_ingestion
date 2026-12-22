import pytest

from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage5.mark_deleted")
IDS = [r["id"] for r in load_day(3)]


@pytest.fixture
def table(conn):
    create_bookings_table(conn, "bookings")
    insert_bookings(conn, "bookings", load_day(2) + load_day(3)[-30:])
    conn.execute("ALTER TABLE bookings ADD COLUMN is_deleted BOOLEAN DEFAULT false")
    return conn


def deleted(conn):
    return [r[0] for r in conn.execute("SELECT id FROM bookings WHERE is_deleted ORDER BY id").fetchall()]


def test_marks_the_missing_bookings(table):
    n = call(module.mark_deleted, table, IDS)
    assert deleted(table) == [77, 305, 460], f"Marked {deleted(table)[:5]}, expected 77, 305 and 460."
    assert n == 3, "Return how many bookings are marked: 3."


def test_no_row_is_removed(table):
    call(module.mark_deleted, table, IDS)
    assert table.execute("SELECT count(*) FROM bookings").fetchone()[0] == 570, "Keep all 570 rows. Set is_deleted, do not delete."


def test_a_booking_can_come_back(table):
    call(module.mark_deleted, table, IDS)
    n = call(module.mark_deleted, table, IDS + [77])
    assert deleted(table) == [305, 460], "Booking 77 is in the source again, so is_deleted should be false."
    assert n == 2, f"Two bookings are marked now, but you returned {n}. Count the marked rows in the table."


def test_refuses_an_empty_list(table):
    with pytest.raises(ValueError):
        call(module.mark_deleted, table, [])
        pytest.fail("An empty id list means a broken extract. Raise ValueError and change nothing.")
    assert deleted(table) == [], "An empty id list marked bookings as deleted. Check it first."
