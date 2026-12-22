"""Exercise: load a CSV file as it is.

data/files/listings.csv is a sheet that people type by hand. Look at it first:

    head -5 data/files/listings.csv

TASK: write SQL that creates the table raw_listings from the file.
- Create the table with CREATE OR REPLACE TABLE raw_listings AS SELECT ...
- Read the file with read_csv. The separator is a semicolon and the first line is the header.
- Load every column as text. Fix nothing: Hanio and 12,5 stay as they are.
"""

LOAD_LISTINGS = """
-- your SQL here
"""
