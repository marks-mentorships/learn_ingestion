import pytest

from checks.conftest import call, load_exercise

module = load_exercise("stage5.replace_day")


@pytest.fixture
def table(conn):
    conn.execute("CREATE TABLE raw_payments (payment_id VARCHAR, booking_id BIGINT, amount BIGINT, paid_on DATE)")
    return conn


def per_day(conn):
    return dict(conn.execute("SELECT paid_on::VARCHAR, count(*) FROM raw_payments GROUP BY 1").fetchall())


def test_loads_a_day(table):
    assert call(module.replace_day, table, "2020-01-11") == 44, "Return the number of rows for that day: 44."
    assert per_day(table) == {"2020-01-11": 44}, "raw_payments should hold the 44 payments of 2020-01-11."


def test_second_run_does_not_double(table):
    call(module.replace_day, table, "2020-01-11")
    call(module.replace_day, table, "2020-01-11")
    assert per_day(table) == {"2020-01-11": 44}, "Loading a day twice doubled it. Delete that day before the insert."


def test_other_days_stay(table):
    call(module.replace_day, table, "2020-01-10")
    call(module.replace_day, table, "2020-01-11")
    assert per_day(table) == {"2020-01-10": 39, "2020-01-11": 44}, "Delete only the rows of the day you are loading."


def test_missing_file_deletes_nothing(table):
    table.execute("INSERT INTO raw_payments VALUES ('pay_x', 1, 1, DATE '2020-02-01')")
    with pytest.raises(Exception):
        call(module.replace_day, table, "2020-02-01")
        pytest.fail("There is no file for that day, but replace_day hid the error. Raise it again after ROLLBACK.")
    rows = None
    try:
        rows = per_day(table)
    except Exception:
        pass
    if rows is None:
        pytest.fail("The connection is stuck in a failed transaction. Call ROLLBACK when something fails.")
    assert rows == {"2020-02-01": 1}, "There is no file for that day, but its rows were deleted. Use one transaction."


def test_failed_insert_brings_the_day_back(conn):
    conn.execute("CREATE TABLE raw_payments (payment_id VARCHAR PRIMARY KEY, booking_id BIGINT, amount BIGINT, paid_on DATE)")
    conn.execute("""INSERT INTO raw_payments SELECT payment_id, 1, 1, DATE '2020-02-01'
                    FROM read_json('data/files/payments_2020-01-11.jsonl') LIMIT 1""")  # this id blocks the insert
    conn.execute("INSERT INTO raw_payments VALUES ('pay_old', 1, 1, DATE '2020-01-11')")
    rows = {}
    try:
        call(module.replace_day, conn, "2020-01-11")
    except Exception:
        pass
    try:
        rows = per_day(conn)
    except Exception:
        pass
    assert rows.get("2020-01-11"), "The insert failed and the day is gone. Put DELETE and INSERT in one transaction, with ROLLBACK."
