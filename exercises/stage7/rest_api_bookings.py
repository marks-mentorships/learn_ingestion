"""Exercise: describe the API, and let dlt do the requests.

run_pipeline() is written for you. rest_api_source() reads a dict that describes the API.

TASK: finish bookings_config(base_url, api_key). The parts to fill in:
- auth: a bearer token.
- paginator: type "cursor". The next cursor is in the field next_cursor,
  and you send it back as the parameter cursor.
- data_selector: the field of the answer that holds the rows.
- incremental: the cursor field is updated_at, and the first run starts at
  "2019-01-01T00:00:00Z".
- params: also send updated_since. dlt puts the saved value where you write
  "{incremental.start_value}".
"""

import dlt
from dlt.sources.rest_api import rest_api_source


def bookings_config(base_url: str, api_key: str) -> dict:
    return {
        "client": {
            "base_url": base_url,
            # TODO: "auth": {...},
            # TODO: "paginator": {...},
        },
        "resources": [
            {
                "name": "bookings",
                "primary_key": "id",
                "write_disposition": "merge",
                "endpoint": {
                    "path": "v2/bookings",
                    "params": {"limit": 100},  # TODO: add "updated_since": "{incremental.start_value}"
                    # TODO: "data_selector": ...,
                    # TODO: "incremental": {...},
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


if __name__ == "__main__":  # start the API first: python -m source.api
    from pathlib import Path

    Path("work").mkdir(exist_ok=True)
    print(run_pipeline("http://127.0.0.1:8765", "learn-key", "work/dlt_rest.duckdb", "work/pipelines"))
