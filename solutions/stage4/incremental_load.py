from source.client import fetch_bookings
from source.warehouse import create_bookings_table, insert_bookings, read_state, write_state


def incremental_load(conn, base_url: str) -> int:
    since = read_state(conn, "bookings")
    rows = fetch_bookings(base_url, since=since)
    create_bookings_table(conn, "raw_bookings_log")
    insert_bookings(conn, "raw_bookings_log", rows)
    if rows:
        write_state(conn, "bookings", max(row["updated_at"] for row in rows))
    return len(rows)
