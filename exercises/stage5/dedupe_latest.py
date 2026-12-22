"""Exercise: keep the latest version of each booking.

raw_bookings_log has every version you ever fetched, so a booking can be there many times.
It has the columns of a booking plus batch_id: 1 for the first load, 2 for the second, and so on.
The checker creates it for you.

TASK: write SQL that creates the table stg_bookings with one row per id.
- Keep the row with the latest updated_at.
- If two rows of a booking have the same updated_at, keep the one with the highest batch_id.
"""

LATEST_BOOKINGS = """
-- your SQL here
"""
