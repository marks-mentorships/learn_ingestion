from source.warehouse import create_bookings_table, insert_bookings


def full_refresh(conn, rows) -> int:
    conn.execute("DROP TABLE IF EXISTS raw_bookings_new")
    create_bookings_table(conn, "raw_bookings_new")
    insert_bookings(conn, "raw_bookings_new", rows)
    conn.execute("BEGIN")
    conn.execute("DROP TABLE IF EXISTS raw_bookings")
    conn.execute("ALTER TABLE raw_bookings_new RENAME TO raw_bookings")
    conn.execute("COMMIT")
    return conn.execute("SELECT count(*) FROM raw_bookings").fetchone()[0]
