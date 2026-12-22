"""Exercise: give the listings real types.

raw_listings has five VARCHAR columns: listing_id, name, city, district_code, commission_pct.
The checker creates it for you.

TASK: write SQL that creates the table stg_listings with all 12 rows and these columns:
- listing_id      INTEGER
- name, city, district_code   VARCHAR, unchanged
- commission_pct  DECIMAL(5, 2). Some rows use a comma: 12,5 means 12.5.
  A value that is not a number (n/a) or is missing becomes NULL. Do not lose the row.
"""

TYPE_LISTINGS = """
-- your SQL here
"""
