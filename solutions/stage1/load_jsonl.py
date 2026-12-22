LOAD_PAYMENTS = """
CREATE OR REPLACE TABLE raw_payments AS
SELECT
    payment_id,
    booking_id,
    amount,
    method.type AS method_type,
    method.last4 AS card_last4,
    paid_at AT TIME ZONE 'UTC' AS paid_at
FROM read_json('data/files/payments_2020-01-10.jsonl', format = 'newline_delimited');
"""
