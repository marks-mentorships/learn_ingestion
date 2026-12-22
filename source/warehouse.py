"""The local warehouse: one DuckDB file, work/warehouse.duckdb.

    python -m source.warehouse "SELECT count(*) FROM raw_bookings"
    python -m source.warehouse "SHOW TABLES"
    python -m source.warehouse --db work/dlt_first.duckdb "SHOW ALL TABLES"
"""

import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
WAREHOUSE = ROOT / "work" / "warehouse.duckdb"
COLUMNS = ["id", "user_id", "listing_id", "status", "nights", "amount", "created_at", "updated_at"]


def connect(path: Path | str = WAREHOUSE) -> duckdb.DuckDBPyConnection:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(path))


def create_bookings_table(conn, table: str) -> None:
    """Create `table` for bookings if it does not exist. Timestamps are UTC."""
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS {table} (
            id BIGINT, user_id BIGINT, listing_id BIGINT, status VARCHAR,
            nights BIGINT, amount BIGINT, created_at TIMESTAMP, updated_at TIMESTAMP
        )""")


def insert_bookings(conn, table: str, rows) -> None:
    """Append API rows to `table`. Fields the table does not have are ignored."""
    values = [[row.get(c) for c in COLUMNS] for row in rows]
    if values:
        marks = ", ".join("?" for _ in COLUMNS)
        conn.executemany(f"INSERT INTO {table} ({', '.join(COLUMNS)}) VALUES ({marks})", values)


def upsert_bookings(conn, table: str, rows) -> None:
    """Insert new ids and update known ids, unless the stored row is newer. Safe to repeat."""
    create_bookings_table(conn, table)
    conn.execute("DROP TABLE IF EXISTS _batch")
    create_bookings_table(conn, "_batch")
    insert_bookings(conn, "_batch", rows)
    sets = ", ".join(f"{c} = s.{c}" for c in COLUMNS)
    values = ", ".join(f"s.{c}" for c in COLUMNS)
    conn.execute(f"""
        MERGE INTO {table} AS t
        USING (SELECT * FROM _batch QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC) = 1) AS s
        ON t.id = s.id
        WHEN MATCHED AND s.updated_at >= t.updated_at THEN UPDATE SET {sets}
        WHEN NOT MATCHED THEN INSERT ({', '.join(COLUMNS)}) VALUES ({values})""")
    conn.execute("DROP TABLE _batch")


def read_state(conn, stream: str) -> str | None:
    """The saved watermark of `stream`, or None before the first load."""
    conn.execute("CREATE TABLE IF NOT EXISTS _ingest_state (stream VARCHAR PRIMARY KEY, cursor_value VARCHAR NOT NULL)")
    row = conn.execute("SELECT cursor_value FROM _ingest_state WHERE stream = ?", [stream]).fetchone()
    return row[0] if row else None


def write_state(conn, stream: str, cursor_value: str) -> None:
    """Save the watermark of `stream`, replacing the old one."""
    conn.execute("CREATE TABLE IF NOT EXISTS _ingest_state (stream VARCHAR PRIMARY KEY, cursor_value VARCHAR NOT NULL)")
    conn.execute("INSERT OR REPLACE INTO _ingest_state VALUES (?, ?)", [stream, cursor_value])


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m source.warehouse")
    parser.add_argument("sql")
    parser.add_argument("--db", default=str(WAREHOUSE))
    args = parser.parse_args()
    found = Path(args.db).exists()
    if not found:
        print(f"{args.db} does not exist yet, so this runs on an empty database.")
    try:
        with duckdb.connect(args.db, read_only=True) if found else duckdb.connect() as conn:
            conn.sql(args.sql).show(max_width=160)
    except duckdb.Error as e:
        raise SystemExit(str(e))


if __name__ == "__main__":
    main()
