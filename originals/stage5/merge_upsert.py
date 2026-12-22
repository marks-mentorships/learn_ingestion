"""Exercise: merge a batch into a table.

bookings and new_bookings both have the columns id, status, amount, updated_at.
new_bookings holds one batch, with one row per id. (It has a few more columns. Ignore them.)

TASK: write one MERGE INTO statement that puts new_bookings into bookings.
- Match on id.
- Known id: update status, amount and updated_at, but only if the new row is
  not older than the stored one.
- New id: insert it.
"""

MERGE_BOOKINGS = """
-- your SQL here
"""
