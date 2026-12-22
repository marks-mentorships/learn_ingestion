def load_bookings(conn, rows: list[dict]) -> int:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw_bookings (
            id INTEGER, user_id INTEGER, listing_id INTEGER, created_at TIMESTAMP
        )""")
    conn.executemany(
        "INSERT INTO raw_bookings VALUES (?, ?, ?, ?)",
        [[r["id"], r["user_id"], r["listing_id"], r["created_at"]] for r in rows],
    )
    return conn.execute("SELECT count(*) FROM raw_bookings").fetchone()[0]
