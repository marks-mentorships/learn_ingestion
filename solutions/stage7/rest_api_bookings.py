import dlt
from dlt.sources.rest_api import rest_api_source


def bookings_config(base_url: str, api_key: str) -> dict:
    return {
        "client": {
            "base_url": base_url,
            "auth": {"type": "bearer", "token": api_key},
            "paginator": {"type": "cursor", "cursor_path": "next_cursor", "cursor_param": "cursor"},
        },
        "resources": [
            {
                "name": "bookings",
                "primary_key": "id",
                "write_disposition": "merge",
                "endpoint": {
                    "path": "v2/bookings",
                    "params": {"limit": 100, "updated_since": "{incremental.start_value}"},
                    "data_selector": "data",
                    "incremental": {"cursor_path": "updated_at", "initial_value": "2019-01-01T00:00:00Z"},
                },
            }
        ],
    }


def run_pipeline(base_url: str, api_key: str, db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_rest",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(rest_api_source(bookings_config(base_url, api_key)))
