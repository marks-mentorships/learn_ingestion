from datetime import datetime

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage0.first_load")
ROWS = load_day(1)[42:45]


def test_returns_the_number_of_rows(conn):
    assert call(module.load_bookings, conn, ROWS) == 3, "Return the number of rows in raw_bookings: 3 here."


def test_table_holds_the_rows(conn):
    call(module.load_bookings, conn, ROWS)
    rows = conn.execute("SELECT id, user_id, listing_id, created_at FROM raw_bookings ORDER BY id").fetchall()
    assert len(rows) == 3, "raw_bookings should hold the 3 rows you were given."
    assert rows[1] == (44, 5, 2, datetime(2020, 1, 4, 9, 30)), "Row 44 should be user 5, listing 2, 2020-01-04 09:30 as a TIMESTAMP."


def test_second_load_does_not_fail(conn):
    call(module.load_bookings, conn, ROWS[:1])
    assert call(module.load_bookings, conn, ROWS[1:]) == 3, "A second load should add to the table. Use CREATE TABLE IF NOT EXISTS."
