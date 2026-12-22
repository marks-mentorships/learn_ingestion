import dlt

from source.client import fetch_bookings


@dlt.resource(name="bookings", primary_key="id", write_disposition="merge")
def bookings(base_url: str, updated_at=dlt.sources.incremental("updated_at")):
    yield fetch_bookings(base_url, since=updated_at.last_value)


def run_pipeline(base_url: str, db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_incremental",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(bookings(base_url))
