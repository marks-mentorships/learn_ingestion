from datetime import datetime, timedelta


def failed_checks(conn, source_count: int, now: datetime, max_age_hours: int = 24) -> list[str]:
    total, ids, empty, newest = conn.execute("""
        SELECT count(*), count(DISTINCT id), count(*) FILTER (WHERE listing_id IS NULL), max(updated_at)
        FROM bookings
    """).fetchone()
    failed = []
    if total != source_count:
        failed.append("row_count")
    if ids != total:
        failed.append("unique_id")
    if empty:
        failed.append("listing_id_filled")
    if newest is None or now - newest > timedelta(hours=max_age_hours):
        failed.append("fresh")
    return failed
