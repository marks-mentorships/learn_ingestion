"""Exercise: your first dlt pipeline.

TASK: write load_bookings(rows, db_path, pipelines_dir).
- Create a pipeline with dlt.pipeline:
    pipeline_name "bookings", destination dlt.destinations.duckdb(db_path),
    dataset_name "raw", pipelines_dir pipelines_dir
- Run it on `rows` with table_name "bookings". Every run replaces the table.
- Return what pipeline.run returns.
"""

import dlt


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    from pathlib import Path

    from source.api import load_day

    Path("work").mkdir(exist_ok=True)
    print(load_bookings(load_day(1), "work/dlt_first.duckdb", "work/pipelines"))
