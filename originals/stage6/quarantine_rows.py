"""Exercise: set bad rows aside, and load the good ones.

On day 4 some bookings arrive with problems: an amount sent as text ("450000"), an amount
that is not a number ("n/a"), and an empty listing_id.

TASK: write split_rows(rows). Return two lists: good, bad.
- A row is bad if listing_id is None, or if amount cannot be turned into an int.
  Add {"row": row, "reason": "..."} to bad. The reason names the field.
- Every other row is good. Its amount must be an int: "450000" becomes 450000.
- Do not change the dicts in `rows`. Build new ones.
"""


def split_rows(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    good, bad = [], []
    # TODO: sort each row into good or bad
    raise NotImplementedError
