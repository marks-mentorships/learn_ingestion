import time
from datetime import datetime, timedelta

from source.client import fetch_bookings, fetch_ids
from source.warehouse import connect, read_state, upsert_bookings, write_state

FORMAT = "%Y-%m-%dT%H:%M:%SZ"
LOOKBACK = timedelta(hours=3)


def run(base_url: str, db_path: str, sleep=time.sleep) -> dict:
    conn = connect(db_path)
    try:
        watermark = read_state(conn, "bookings")
        since = (datetime.strptime(watermark, FORMAT) - LOOKBACK).strftime(FORMAT) if watermark else None
        rows = fetch_bookings(base_url, since=since, sleep=sleep)
        ids = fetch_ids(base_url, sleep=sleep)
        if not ids:
            raise ValueError("The source returned no ids.")
        conn.execute("BEGIN")
        try:
            upsert_bookings(conn, "bookings", rows)
            conn.execute("ALTER TABLE bookings ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT false")
            conn.execute("UPDATE bookings SET is_deleted = NOT list_contains(?::BIGINT[], id)", [ids])
            if rows:
                write_state(conn, "bookings", max(row["updated_at"] for row in rows))
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        total, deleted = conn.execute("SELECT count(*), count(*) FILTER (WHERE is_deleted) FROM bookings").fetchone()
        return {"fetched": len(rows), "total": total, "deleted": deleted}
    finally:
        conn.close()
