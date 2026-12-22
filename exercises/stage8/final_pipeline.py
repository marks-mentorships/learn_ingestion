"""Exercise: the whole pipeline.

TASK: write run(base_url, db_path, sleep). It must be safe to run again at any time.
1. Open the warehouse with connect(db_path) and read the state of "bookings".
2. Go back 3 hours from the saved watermark. First run: no watermark, fetch everything.
3. Fetch the changed bookings first, then the list of ids. Pass sleep=sleep to both.
   (The other way round, a booking made in between would look deleted.)
   If the list of ids is empty, the extract is broken: raise ValueError and change no booking.
4. In one transaction:
   - upsert the rows into the table bookings
   - add the column is_deleted if it is missing, and set it: true for every booking
     whose id is not in the list of ids
   - save the largest updated_at as the new watermark
5. Close the connection, also when something fails.
6. Return {"fetched": rows fetched, "total": rows in bookings, "deleted": rows marked deleted}.
"""

import time
from datetime import datetime, timedelta

from source.client import fetch_bookings, fetch_ids
from source.warehouse import connect, read_state, upsert_bookings, write_state

FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def run(base_url: str, db_path: str, sleep=time.sleep) -> dict:
    # TODO
    raise NotImplementedError


if __name__ == "__main__":  # run it with the API on --day 1, 2 and 3. Add --flaky if you like.
    print(run("http://127.0.0.1:8765", "work/final.duckdb"))
