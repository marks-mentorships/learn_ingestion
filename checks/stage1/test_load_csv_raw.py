from checks.conftest import load_exercise, run_sql

module = load_exercise("stage1.load_csv_raw")


def prepare(conn):
    run_sql(conn, module, "LOAD_LISTINGS")
    return conn


def test_all_rows_and_columns(conn):
    table = prepare(conn)
    assert table.execute("SELECT count(*) FROM raw_listings").fetchone()[0] == 12, "raw_listings should have 12 rows."
    names = [r[0] for r in table.execute("DESCRIBE raw_listings").fetchall()]
    assert names == ["listing_id", "name", "city", "district_code", "commission_pct"], f"Columns are {names}. Check delim and header."


def test_every_column_is_text(conn):
    table = prepare(conn)
    typed = [r[0] for r in table.execute("DESCRIBE raw_listings").fetchall() if r[1] != "VARCHAR"]
    assert not typed, f"These columns are not VARCHAR: {typed}. Load the file with all_varchar = true."


def test_values_are_untouched(conn):
    table = prepare(conn)
    row = table.execute("SELECT city, district_code, commission_pct FROM raw_listings WHERE name = 'Old Quarter Loft'").fetchone()
    assert row == ("Hanio", "002", "12,5"), f"Listing 2 is {row}. Raw data must match the file, mistakes included."
