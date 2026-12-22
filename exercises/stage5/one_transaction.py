"""Exercise: save the rows and the watermark together.

If the program stops between the two, the warehouse and the state disagree. One transaction
means both are saved, or neither is.

TASK: write load_batch(conn, rows, watermark).
- Start a transaction with BEGIN.
- upsert_bookings(conn, "bookings", rows), then write_state(conn, "bookings", watermark).
- COMMIT.
- If anything fails: ROLLBACK, then raise the error again.
"""

from source.warehouse import upsert_bookings, write_state


def load_batch(conn, rows: list[dict], watermark: str) -> None:
    # TODO
    raise NotImplementedError
