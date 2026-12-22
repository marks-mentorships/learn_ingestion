def mark_deleted(conn, source_ids: list[int]) -> int:
    if not source_ids:
        raise ValueError("The source returned no ids. Refusing to mark every booking as deleted.")
    conn.execute("CREATE OR REPLACE TEMP TABLE source_ids AS SELECT unnest(?::BIGINT[]) AS id", [source_ids])
    conn.execute("UPDATE bookings SET is_deleted = id NOT IN (SELECT id FROM source_ids)")
    return conn.execute("SELECT count(*) FROM bookings WHERE is_deleted").fetchone()[0]
