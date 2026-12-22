from datetime import datetime

import pytest

from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage8.load_checks")
NOW = datetime(2020, 1, 13, 6, 0)


@pytest.fixture
def table(conn):
    create_bookings_table(conn, "bookings")
    insert_bookings(conn, "bookings", load_day(3))
    return conn


def failed(conn, source_count=567, now=NOW, **kwargs):
    return call(module.failed_checks, conn, source_count, now, **kwargs)


def test_good_load(table):
    assert failed(table) == [], "This load is fine. Return an empty list."


def test_row_count(table):
    assert failed(table, source_count=570) == ["row_count"], "The source has 570 rows and the table 567. Return [\"row_count\"]."


def test_duplicates(table):
    insert_bookings(table, "bookings", load_day(3)[:1])
    assert failed(table, source_count=568) == ["unique_id"], "Booking 1 is there twice. Return [\"unique_id\"]."


def test_empty_listing(table):
    table.execute("UPDATE bookings SET listing_id = NULL WHERE id = 5")
    assert failed(table) == ["listing_id_filled"], "Booking 5 has no listing_id. Return [\"listing_id_filled\"]."


def test_old_data(table):
    assert failed(table, now=datetime(2020, 1, 15)) == ["fresh"], "The newest row is 2 days old. Return [\"fresh\"]."
    assert failed(table, now=datetime(2020, 1, 15), max_age_hours=72) == [], "With max_age_hours=72, 2 days is fresh enough. Use the argument."


def test_empty_table(table):
    table.execute("DELETE FROM bookings")
    assert failed(table) == ["row_count", "fresh"], "An empty table fails row_count and fresh, in that order. max() gives None there."
