"""Exercise: upsert with dlt.

This is the merge from stage 5, with two arguments instead of a MERGE statement.

TASK: write load_bookings(rows, db_path, pipelines_dir).
- Create a pipeline like the last one, with pipeline_name "bookings_merge".
- Run it on `rows` with table_name "bookings", so that a known id is updated
  and a new id is inserted.
"""

import dlt


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    # TODO
    raise NotImplementedError
