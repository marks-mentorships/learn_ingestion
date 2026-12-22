"""Exercise: find the new watermark.

updated_at is text such as "2020-01-10T23:59:30Z". In this format, a later time is also
a larger string, so you can compare the values as they are.

TASK: write new_watermark(rows, previous).
- Return the largest updated_at of the rows. They are not always in order.
- No rows: return previous.
- previous is None on the first run.
- Never return a value older than previous.
"""


def new_watermark(rows: list[dict], previous: str | None) -> str | None:
    # TODO
    raise NotImplementedError
