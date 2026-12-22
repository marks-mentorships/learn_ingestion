STAGE_BOOKINGS = """
CREATE OR REPLACE VIEW stg_bookings AS
SELECT
    id,
    coalesce(night_count, nights) AS nights,
    coalesce(channel, 'unknown') AS channel
FROM raw_bookings;
"""
