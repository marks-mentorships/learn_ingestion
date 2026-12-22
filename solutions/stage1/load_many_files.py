LOAD_ALL_PAYMENTS = """
CREATE OR REPLACE TABLE raw_payments AS
SELECT
    payment_id,
    booking_id,
    amount,
    filename AS source_file,
    now() AS loaded_at
FROM read_json('data/files/payments_*.jsonl', format = 'newline_delimited', filename = true);
"""
