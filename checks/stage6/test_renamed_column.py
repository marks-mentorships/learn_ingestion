from source.api import load_day
from checks.conftest import load_exercise, run_sql

module = load_exercise("stage6.renamed_column")
ROWS = load_day(4)


def prepare(conn):
    conn.execute("CREATE TABLE raw_bookings (id BIGINT, nights BIGINT, night_count BIGINT, channel VARCHAR)")
    conn.executemany("INSERT INTO raw_bookings VALUES (?, ?, ?, ?)",
                     [[r["id"], r.get("nights"), r.get("night_count"), r.get("channel")] for r in ROWS])
    run_sql(conn, module, "STAGE_BOOKINGS")
    return conn


def test_columns(conn):
    view = prepare(conn)
    names = [r[0] for r in view.execute("DESCRIBE stg_bookings").fetchall()]
    assert names == ["id", "nights", "channel"], f"stg_bookings has {names}, expected id, nights and channel."


def test_nights_from_both_names(conn):
    view = prepare(conn)
    got = dict(view.execute("SELECT id, nights FROM stg_bookings").fetchall())
    want = {r["id"]: r.get("nights", r.get("night_count")) for r in ROWS}
    wrong = [i for i in want if got.get(i) != want[i]]
    assert not wrong, f"nights is wrong for {len(wrong)} bookings, for example {wrong[:3]}. Use coalesce on both columns."


def test_channel_default(conn):
    view = prepare(conn)
    n = view.execute("SELECT count(*) FROM stg_bookings WHERE channel = 'unknown'").fetchone()[0]
    assert n == 567, f"{n} bookings have the channel 'unknown', expected the 567 from before the change."


def test_it_is_a_view(conn):
    view = prepare(conn)
    n = view.execute("SELECT count(*) FROM duckdb_views() WHERE view_name = 'stg_bookings'").fetchone()[0]
    assert n == 1, "stg_bookings is a table. Use CREATE OR REPLACE VIEW, so it always shows the raw rows of now."
