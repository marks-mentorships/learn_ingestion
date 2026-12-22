"""Exercise: replace a whole table safely.

`rows` can fail halfway, because it comes from the API. The old table must survive that.

TASK: write full_refresh(conn, rows).
- Load the rows into a new table, raw_bookings_new. Start with an empty one every time.
- When all rows are in, swap in one transaction: BEGIN, drop raw_bookings,
  rename raw_bookings_new to raw_bookings, COMMIT.
- Return the number of rows in raw_bookings.

Two helpers are ready:
    create_bookings_table(conn, "name")    creates an empty table for bookings, if it is missing
    insert_bookings(conn, "name", rows)    appends the rows
"""

from source.warehouse import create_bookings_table, insert_bookings


def full_refresh(conn, rows) -> int:
    # TODO: fill raw_bookings_new, then swap
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    from source.client import fetch_bookings
    from source.warehouse import connect

    print(full_refresh(connect(), fetch_bookings("http://127.0.0.1:8765")), "rows in raw_bookings")
