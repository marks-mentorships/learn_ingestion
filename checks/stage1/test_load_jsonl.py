from datetime import datetime

from checks.conftest import load_exercise, run_sql

module = load_exercise("stage1.load_jsonl")


def prepare(conn):
    run_sql(conn, module, "LOAD_PAYMENTS")
    return conn


def test_columns(conn):
    table = prepare(conn)
    names = [r[0] for r in table.execute("DESCRIBE raw_payments").fetchall()]
    assert names == ["payment_id", "booking_id", "amount", "method_type", "card_last4", "paid_at"], f"Columns are {names}."


def test_rows(conn):
    table = prepare(conn)
    assert table.execute("SELECT count(*) FROM raw_payments").fetchone()[0] == 39, "raw_payments should have 39 rows, one per line."


def test_nested_fields(conn):
    table = prepare(conn)
    cards, cash = table.execute("""SELECT count(*) FILTER (WHERE method_type = 'card' AND length(card_last4) = 4),
        count(*) FILTER (WHERE method_type = 'cash' AND card_last4 IS NULL) FROM raw_payments""").fetchone()
    assert cards + cash == 39 and cards and cash, "Cards need a 4 character card_last4. Cash payments have none, so NULL."


def test_paid_at_is_a_timestamp(conn):
    table = prepare(conn)
    kind = {r[0]: r[1] for r in table.execute("DESCRIBE raw_payments").fetchall()}["paid_at"]
    assert kind == "TIMESTAMP", f"paid_at is {kind}, expected TIMESTAMP."
    value = table.execute("SELECT max(paid_at) FROM raw_payments").fetchone()[0]
    assert value == datetime(2020, 1, 10, 23, 59, 30), f"The last payment is at {value}, expected 23:59:30 UTC. Use AT TIME ZONE 'UTC', not a cast."
