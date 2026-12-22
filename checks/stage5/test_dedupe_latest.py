from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import load_exercise, run_sql

module = load_exercise("stage5.dedupe_latest")


def prepare(conn):
    create_bookings_table(conn, "raw_bookings_log")
    conn.execute("ALTER TABLE raw_bookings_log ADD COLUMN batch_id INTEGER")
    day2 = [r for r in load_day(2) if r["updated_at"] >= "2020-01-10T23:59:30Z"]
    fixed = [{**load_day(1)[43], "amount": 1_300_000}]
    for batch, rows in ((1, load_day(1)), (3, fixed), (4, load_day(1)[400:401]), (2, day2)):  # not in order, and 4 is a replay
        insert_bookings(conn, "raw_bookings_log", rows)
        conn.execute("UPDATE raw_bookings_log SET batch_id = ? WHERE batch_id IS NULL", [batch])
    run_sql(conn, module, "LATEST_BOOKINGS")
    return conn


def test_one_row_per_booking(conn):
    table = prepare(conn)
    n = table.execute("SELECT count(*), count(DISTINCT id) FROM stg_bookings").fetchone()
    assert n == (540, 540), f"stg_bookings has {n[0]} rows and {n[1]} different ids, expected 540 of each."


def test_keeps_the_newest_version(conn):
    table = prepare(conn)
    want = {r["id"]: r["status"] for r in load_day(2)}
    got = dict(table.execute("SELECT id, status FROM stg_bookings").fetchall())
    wrong = sorted(i for i in want if got.get(i) != want[i])
    assert not wrong, f"{len(wrong)} bookings have an old status, for example {wrong[:3]}. Order by updated_at DESC first, then batch_id DESC."


def test_breaks_ties_with_the_batch(conn):
    table = prepare(conn)
    amount = table.execute("SELECT amount FROM stg_bookings WHERE id = 44").fetchone()[0]
    assert amount == 1_300_000, "Booking 44 came twice with the same updated_at. Keep the row with the highest batch_id."
