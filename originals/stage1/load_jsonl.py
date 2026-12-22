"""Exercise: load a JSON Lines file with a nested field.

data/files/payments_2020-01-10.jsonl has one payment per line. Look at two lines:

    head -2 data/files/payments_2020-01-10.jsonl

TASK: write SQL that creates the table raw_payments with these columns, in this order:
- payment_id, booking_id, amount   as they are in the file
- method_type    the "type" inside "method"
- card_last4     the "last4" inside "method" (cash payments have none: NULL)
- paid_at        as a TIMESTAMP in UTC. DuckDB reads it as TIMESTAMP WITH TIME ZONE,
                 so convert it with AT TIME ZONE 'UTC'
"""

LOAD_PAYMENTS = """
-- your SQL here
"""
