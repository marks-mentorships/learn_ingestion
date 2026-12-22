import duckdb

from source.api import API_KEY
from checks.conftest import call, load_exercise

module = load_exercise("stage7.rest_api_bookings")


def run(tmp_path, server):
    call(module.run_pipeline, server.url, API_KEY, str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))
    with duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True) as conn:
        return conn.execute("SELECT count(*), count(DISTINCT id) FROM raw.bookings").fetchone()


def test_loads_every_page(api, tmp_path):
    server = api()
    assert run(tmp_path, server) == (500, 500), "raw.bookings should have 500 rows. Check paginator and data_selector."
    cursors = [r["params"].get("cursor") for r in server.requests]
    assert len(cursors) == 5 and len(set(cursors)) == 5, f"Expected 5 requests with limit=100, got {len(cursors)}."


def test_second_run_is_incremental(api, tmp_path):
    server = api()
    run(tmp_path, server)
    before = len(server.requests)
    server.set_day(2)
    rows = run(tmp_path, server)
    since = server.requests[before]["params"].get("updated_since")
    assert since == "2020-01-10T23:59:30Z", f"The second run sent updated_since={since}. Add the incremental block to the endpoint."
    assert rows == (540, 540), f"After day 2 there are {rows[0]} rows, expected 540."
