import pytest

from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage6.add_columns")
ROW = {k: v for k, v in load_day(4)[-1].items() if k not in ("contact", "extras")}


@pytest.fixture
def table(conn):
    create_bookings_table(conn, "raw_bookings")
    insert_bookings(conn, "raw_bookings", load_day(1))
    return conn


def types(conn):
    return {r[0]: r[1] for r in conn.execute("DESCRIBE raw_bookings").fetchall()}


def test_adds_the_new_columns(table):
    added = call(module.add_missing_columns, table, "raw_bookings", ROW)
    assert sorted(added or []) == ["channel", "night_count"], f"You returned {added}, expected the two new names."
    got = types(table)
    assert (got.get("night_count"), got.get("channel")) == ("BIGINT", "VARCHAR"), "night_count should be BIGINT and channel VARCHAR."


def test_old_rows_stay(table):
    call(module.add_missing_columns, table, "raw_bookings", ROW)
    n = table.execute("SELECT count(*) FROM raw_bookings WHERE channel IS NULL AND nights IS NOT NULL").fetchone()[0]
    assert n == 500, "The 500 old rows should stay, with NULL in the new columns."


def test_second_run_adds_nothing(table):
    call(module.add_missing_columns, table, "raw_bookings", ROW)
    assert call(module.add_missing_columns, table, "raw_bookings", ROW) == [], "The columns exist now, so return an empty list."


def test_name_with_a_space(table):
    call(module.add_missing_columns, table, "raw_bookings", {**ROW, "guest note": "late arrival"})
    assert "guest note" in types(table), "A field can be called `guest note`. Put the column name in double quotes."
