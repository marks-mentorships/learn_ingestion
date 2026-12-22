"""Exercise: reload one day without doubling it.

There is one payment file per day: data/files/payments_<day>.jsonl. A payment never changes,
so there is no updated_at. To load a day again, delete that day and insert it again.
The table raw_payments(payment_id, booking_id, amount, paid_on DATE) exists already.

TASK: write replace_day(conn, day). `day` is text such as "2020-01-11".
- In one transaction: delete the rows with that paid_on, then insert the rows of the file
  with paid_on set to the day.
- If anything fails, ROLLBACK and raise the error again.
- Return how many rows raw_payments has for that day.
"""


def replace_day(conn, day: str) -> int:
    path = f"data/files/payments_{day}.jsonl"
    # TODO: BEGIN, DELETE, INSERT ... SELECT ... FROM read_json(?), COMMIT
    raise NotImplementedError
