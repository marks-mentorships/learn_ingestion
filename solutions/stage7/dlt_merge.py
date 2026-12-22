import dlt


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_merge",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(rows, table_name="bookings", write_disposition="merge", primary_key="id")
