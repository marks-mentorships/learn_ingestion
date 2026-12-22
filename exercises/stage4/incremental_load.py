"""Exercise: load only what changed.

TASK: write incremental_load(conn, base_url).
- Read the saved watermark of the stream "bookings".
- Fetch the bookings that changed since then. On the first run the watermark is None: fetch all.
- Append the rows to the table raw_bookings_log. Create it if it is missing.
- Save the largest updated_at of these rows as the new watermark, after the insert.
  If no rows came back, leave the watermark alone.
- Return how many rows you fetched.

Finished helpers (open source/client.py and source/warehouse.py to read them):
    fetch_bookings(base_url, since=...)
    create_bookings_table(conn, table), insert_bookings(conn, table, rows)
    read_state(conn, stream), write_state(conn, stream, value)
"""

from source.client import fetch_bookings
from source.warehouse import create_bookings_table, insert_bookings, read_state, write_state


def incremental_load(conn, base_url: str) -> int:
    # TODO: read state, fetch, append, write state
    raise NotImplementedError


if __name__ == "__main__":  # run it with the API on --day 1, then again with --day 2
    from source.warehouse import connect

    print(incremental_load(connect(), "http://127.0.0.1:8765"), "rows fetched")
