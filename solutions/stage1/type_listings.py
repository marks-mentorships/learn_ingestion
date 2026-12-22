TYPE_LISTINGS = """
CREATE OR REPLACE TABLE stg_listings AS
SELECT
    CAST(listing_id AS INTEGER) AS listing_id,
    name,
    city,
    district_code,
    TRY_CAST(replace(commission_pct, ',', '.') AS DECIMAL(5, 2)) AS commission_pct
FROM raw_listings;
"""
