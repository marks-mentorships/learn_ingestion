from checks.conftest import load_exercise, run_sql

module = load_exercise("stage1.load_many_files")


def prepare(conn):
    run_sql(conn, module, "LOAD_ALL_PAYMENTS")
    return conn


def test_all_files_are_loaded(conn):
    table = prepare(conn)
    n = table.execute("SELECT count(*), count(DISTINCT payment_id) FROM raw_payments").fetchone()
    assert n == (119, 119), f"raw_payments has {n[0]} rows, expected 119 from the three files. Use a * in the path."


def test_columns(conn):
    table = prepare(conn)
    names = [r[0] for r in table.execute("DESCRIBE raw_payments").fetchall()]
    assert names == ["payment_id", "booking_id", "amount", "source_file", "loaded_at"], f"Columns are {names}. Use the five names of the task."


def test_source_file(conn):
    table = prepare(conn)
    files = [r[0] for r in table.execute("SELECT DISTINCT source_file FROM raw_payments ORDER BY 1").fetchall()]
    days = [str(f)[-16:] for f in files]
    assert days == ["2020-01-10.jsonl", "2020-01-11.jsonl", "2020-01-12.jsonl"], f"source_file holds {files}. Fill it from the filename column."


def test_loaded_at(conn):
    table = prepare(conn)
    kind = {r[0]: r[1] for r in table.execute("DESCRIBE raw_payments").fetchall()}.get("loaded_at", "missing")
    assert kind.startswith("TIMESTAMP"), f"loaded_at is {kind}. Fill it with now()."
    fresh = table.execute("SELECT bool_and(loaded_at > now() - INTERVAL 1 DAY) FROM raw_payments").fetchone()[0]
    assert fresh, "loaded_at should be the time of the load: now()."
