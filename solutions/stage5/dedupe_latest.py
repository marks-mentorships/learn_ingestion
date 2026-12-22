LATEST_BOOKINGS = """
CREATE OR REPLACE TABLE stg_bookings AS
SELECT *
FROM raw_bookings_log
QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC, batch_id DESC) = 1;
"""
