"""Exercise: load a folder of daily files, and remember where each row came from.

The payment tool drops one file per day in data/files: payments_2020-01-10.jsonl,
payments_2020-01-11.jsonl and payments_2020-01-12.jsonl.

TASK: write SQL that creates the table raw_payments from all of them with one read_json.
- payment_id, booking_id, amount   as they are in the files
- source_file    the file each row came from
- loaded_at      the time of the load
"""

LOAD_ALL_PAYMENTS = """
-- your SQL here
"""
