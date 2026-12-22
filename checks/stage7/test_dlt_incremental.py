import duckdb

from checks.conftest import call, load_exercise

module = load_exercise("stage7.dlt_incremental")


def run(tmp_path, server):
    call(module.run_pipeline, server.url, str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))
    assert (tmp_path / "pipelines" / "bookings_incremental").is_dir(), "Pass pipeline_name=\"bookings_incremental\" and pipelines_dir=pipelines_dir to dlt.pipeline."
    with duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True) as conn:
        return conn.execute("SELECT count(*), count(DISTINCT id), count(*) FILTER (WHERE id = 501) FROM raw.bookings").fetchone()


def test_first_run(api, tmp_path):
    assert run(tmp_path, api())[:2] == (500, 500), "The first run should load all 500 bookings."


def test_second_run_asks_only_for_changes(api, tmp_path):
    server = api()
    run(tmp_path, server)
    before = len(server.requests)
    server.set_day(2)
    total, distinct, tie = run(tmp_path, server)
    since = server.requests[before]["params"].get("updated_since")
    assert since == "2020-01-10T23:59:30Z", f"The second run sent updated_since={since}. Pass updated_at.last_value to fetch_bookings."
    assert (total, distinct, tie) == (540, 540, 1), f"raw.bookings has {total} rows and {distinct} ids, expected 540. Merge on id."
