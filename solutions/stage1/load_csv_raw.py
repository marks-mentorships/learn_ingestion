LOAD_LISTINGS = """
CREATE OR REPLACE TABLE raw_listings AS
SELECT *
FROM read_csv('data/files/listings.csv', delim = ';', header = true, all_varchar = true);
"""
