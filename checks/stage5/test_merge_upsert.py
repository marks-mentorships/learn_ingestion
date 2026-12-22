from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import load_exercise, run_sql

module = load_exercise("stage5.merge_upsert")
CHANGES = [r for r in load_day(2) if r["updated_at"] >= "2020-01-10T23:59:30Z"]


def merge(conn, rows):
    conn.execute("DROP TABLE IF EXISTS new_bookings")
    create_bookings_table(conn, "new_bookings")
    insert_bookings(conn, "new_bookings", rows)
    run_sql(conn, module, "MERGE_BOOKINGS")


def prepare(conn):
    conn.execute("CREATE TABLE bookings (id BIGINT, status VARCHAR, amount BIGINT, updated_at TIMESTAMP)")
    merge(conn, load_day(1))
    return conn


def state(conn):
    return conn.execute("SELECT id, status, amount, updated_at::VARCHAR FROM bookings ORDER BY id").fetchall()


def test_inserts_new_and_updates_old(conn):
    table = prepare(conn)
    assert len(state(table)) == 500, "Merging day 1 into an empty table should insert 500 rows."
    merge(table, CHANGES)
    rows = {r[0]: r[1] for r in state(table)}
    assert len(state(table)) == 540, f"After the day 2 changes there are {len(state(table))} rows, expected 540."
    assert rows[401] == "cancelled", "Booking 401 changed on day 2. WHEN MATCHED should update its status."


def test_running_twice_changes_nothing(conn):
    table = prepare(conn)
    merge(table, CHANGES)
    once = state(table)
    merge(table, CHANGES)
    assert state(table) == once, "The same batch twice changed the table. A merge must be safe to repeat."


def test_old_batch_does_not_win(conn):
    table = prepare(conn)
    merge(table, CHANGES)
    newest = state(table)
    merge(table, load_day(1))
    assert state(table) == newest, "Replaying day 1 undid newer changes. Update only when s.updated_at >= t.updated_at."


def test_same_time_is_not_older(conn):
    table = prepare(conn)
    merge(table, [{**load_day(1)[43], "amount": 1_300_000}])
    amount = table.execute("SELECT amount FROM bookings WHERE id = 44").fetchone()[0]
    assert amount == 1_300_000, "Booking 44 came again with the same updated_at and a new amount. Use >=, not >, and update amount too."
