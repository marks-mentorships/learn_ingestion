"""Exercise: check a load before anyone uses it.

TASK: write failed_checks(conn, source_count, now, max_age_hours) for the table bookings.
Return the names of the checks that failed, in this order. An empty list means all is well.
- "row_count":         the table does not have source_count rows
- "unique_id":         an id is there more than once
- "listing_id_filled": a listing_id is NULL
- "fresh":             the newest updated_at is more than max_age_hours before `now`,
                       or there are no rows
"""

from datetime import datetime, timedelta


def failed_checks(conn, source_count: int, now: datetime, max_age_hours: int = 24) -> list[str]:
    # TODO
    raise NotImplementedError
