from source.warehouse import upsert_bookings, write_state


def load_batch(conn, rows: list[dict], watermark: str) -> None:
    conn.execute("BEGIN")
    try:
        upsert_bookings(conn, "bookings", rows)
        write_state(conn, "bookings", watermark)
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
