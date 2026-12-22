"""Exercise: decide what may change.

By default dlt lets everything through: a new field becomes a new column, and an amount of
"n/a" lands in an extra column called amount__v_text. Nobody notices.

TASK: fill in CONTRACT, so that
- new tables and new columns are allowed,
- a value that does not fit the type of its column stops the load.
load_bookings() is written for you.
"""

import dlt

CONTRACT = {"tables": "evolve", "columns": "evolve", "data_type": "evolve"}  # TODO


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_contract",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(
        rows, table_name="bookings", write_disposition="merge", primary_key="id", schema_contract=CONTRACT
    )
