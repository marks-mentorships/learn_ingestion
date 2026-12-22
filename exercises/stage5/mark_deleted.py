"""Exercise: find the bookings that were deleted in the source.

A deleted row has no updated_at, so an incremental load never sees it. But the API can list
every id that exists now. An id you have and the source does not was deleted.

TASK: write mark_deleted(conn, source_ids). The table bookings has a column is_deleted BOOLEAN.
- source_ids is a list of ids. If it is empty, the extract is broken:
  raise ValueError and change nothing.
- Set is_deleted to true for every booking whose id is not in source_ids, false for the others.
- Remove no rows.
- Return how many bookings are marked as deleted.
"""


def mark_deleted(conn, source_ids: list[int]) -> int:
    # TODO
    raise NotImplementedError
