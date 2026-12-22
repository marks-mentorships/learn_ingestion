"""Exercise: let dlt remember the cursor.

dlt.sources.incremental("updated_at") keeps the largest updated_at of every run.
updated_at.last_value is None on the first run, and the saved value after that.

TASK 1: finish the resource bookings().
- Name it "bookings". Merge on id.
- Yield the bookings that changed since the last run, with fetch_bookings.
TASK 2: write run_pipeline(base_url, db_path, pipelines_dir).
- pipeline_name "bookings_incremental", destination duckdb at db_path, dataset_name "raw".
- Run bookings(base_url).
"""

import dlt

from source.client import fetch_bookings


@dlt.resource(name="bookings")  # TODO: merge on id
def bookings(base_url: str, updated_at=dlt.sources.incremental("updated_at")):
    # TODO: yield the changed rows
    yield []


def run_pipeline(base_url: str, db_path: str, pipelines_dir: str):
    # TODO
    raise NotImplementedError


if __name__ == "__main__":  # run it with the API on --day 1, then again with --day 2
    from pathlib import Path

    Path("work").mkdir(exist_ok=True)
    print(run_pipeline("http://127.0.0.1:8765", "work/dlt_incremental.duckdb", "work/pipelines"))
