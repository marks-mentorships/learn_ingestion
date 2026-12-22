"""Exercise: load three bookings into DuckDB.

`rows` is a list of dicts from the API, such as
    {"id": 44, "user_id": 5, "listing_id": 2, "created_at": "2020-01-04T09:30:00Z", ...}

TASK: write load_bookings(conn, rows).
- Create the table raw_bookings if it does not exist, with the columns
  id INTEGER, user_id INTEGER, listing_id INTEGER, created_at TIMESTAMP.
- Insert one row per booking. Ignore the other fields.
- Return how many rows raw_bookings has now.
"""


def load_bookings(conn, rows: list[dict]) -> int:
    # TODO: create the table, insert the rows, return the count
    raise NotImplementedError


if __name__ == "__main__":  # python -m exercises.stage0.first_load
    from source.api import load_day
    from source.warehouse import connect

    print(load_bookings(connect(), load_day(1)[42:45]), "rows in raw_bookings")
