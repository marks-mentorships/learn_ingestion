from decimal import Decimal

from checks.conftest import load_exercise, run_sql

module = load_exercise("stage1.type_listings")


def prepare(conn):
    conn.execute("""CREATE TABLE raw_listings AS SELECT * FROM read_csv('data/files/listings.csv',
                    delim = ';', header = true, all_varchar = true)""")
    run_sql(conn, module, "TYPE_LISTINGS")
    return conn


def test_types(conn):
    table = prepare(conn)
    types = {r[0]: r[1] for r in table.execute("DESCRIBE stg_listings").fetchall()}
    want = {"listing_id": "INTEGER", "name": "VARCHAR", "city": "VARCHAR", "district_code": "VARCHAR",
            "commission_pct": "DECIMAL(5,2)"}
    assert types == want, f"Expected INTEGER, three times VARCHAR and DECIMAL(5,2). Your columns are {types}."


def test_decimal_commas(conn):
    table = prepare(conn)
    rows = dict(table.execute("SELECT listing_id, commission_pct FROM stg_listings").fetchall())
    assert (rows[2], rows[5], rows[1]) == (Decimal("12.50"), Decimal("8.50"), Decimal("12.50")), "Turn 12,5 into 12.5 before you cast."


def test_bad_values_become_null(conn):
    table = prepare(conn)
    rows = dict(table.execute("SELECT listing_id, commission_pct FROM stg_listings").fetchall())
    assert len(rows) == 12, f"stg_listings has {len(rows)} listings, expected 12. Keep the rows with a bad commission."
    assert sorted(i for i, v in rows.items() if v is None) == [8, 12], "Only listings 8 (n/a) and 12 (empty) should have a NULL commission."


def test_leading_zeros_stay(conn):
    table = prepare(conn)
    code = table.execute("SELECT district_code FROM stg_listings WHERE listing_id = 11").fetchone()[0]
    assert code == "088", f"District code is {code!r}, expected '088'. It is a code, not a number."
