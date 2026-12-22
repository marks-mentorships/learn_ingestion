def replace_day(conn, day: str) -> int:
    path = f"data/files/payments_{day}.jsonl"
    conn.execute("BEGIN")
    try:
        conn.execute("DELETE FROM raw_payments WHERE paid_on = CAST(? AS DATE)", [day])
        conn.execute(
            """
            INSERT INTO raw_payments (payment_id, booking_id, amount, paid_on)
            SELECT payment_id, booking_id, amount, CAST(? AS DATE)
            FROM read_json(?, format = 'newline_delimited')
            """,
            [day, path],
        )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    return conn.execute("SELECT count(*) FROM raw_payments WHERE paid_on = CAST(? AS DATE)", [day]).fetchone()[0]
