import duckdb
import pytest

from source import warehouse
from source.api import Handler, load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage8.final_pipeline")


@pytest.fixture
def pipeline(api, tmp_path):
    server = api(faults={2: (503, {}), 9: (429, {"Retry-After": "2"})})
    db, slept = str(tmp_path / "final.duckdb"), []

    def run(day):
        server.set_day(day)
        return call(module.run, server.url, db, sleep=slept.append)

    def query(sql):
        with duckdb.connect(db, read_only=True) as conn:
            return conn.execute(sql).fetchall()

    run.query, run.server, run.slept = query, server, slept
    return run


def test_three_days(pipeline):
    got = [pipeline(day) for day in (1, 2, 3)]
    assert [g["total"] for g in got if g] == [500, 540, 570], f"Your totals: {[g and g.get('total') for g in got]}, expected 500, 540, 570."
    assert pipeline.slept == [1, 2], f"The API failed twice, but sleep was called with {pipeline.slept}. Pass sleep=sleep to the fetch helpers."
    assert got[2]["deleted"] == 3, "Three bookings are gone on day 3. Mark them with is_deleted."


def test_warehouse_matches_the_source(pipeline):
    for day in (1, 2, 3):
        pipeline(day)
    got = dict(pipeline.query("SELECT id, status FROM bookings WHERE NOT is_deleted"))
    want = {r["id"]: r["status"] for r in load_day(3)}
    wrong = sorted(i for i in want.keys() | got.keys() if want.get(i) != got.get(i))
    assert not wrong, f"These bookings differ from the source: {wrong[:5]}. 121 and 122 came late (look back 3 hours). 77, 305 and 460 were deleted (mark them)."


def test_only_changes_are_fetched(pipeline):
    pipeline(1)
    before = len(pipeline.server.requests)
    second = pipeline(2)
    asked = [r["params"] for r in pipeline.server.requests[before:] if r["path"] == "/v2/bookings"]
    assert asked and asked[0].get("updated_since"), "The second run asked for everything. Read the saved watermark."
    assert second["fetched"] < 100, f"The second run fetched {second['fetched']} rows. Only changes and the lookback should come."


def test_bookings_before_ids(pipeline):
    pipeline(1)
    paths = [r["path"] for r in pipeline.server.requests]
    assert paths[-1] == "/v2/bookings/ids", "Fetch the bookings first and the list of ids last."


def test_failed_run_saves_nothing(pipeline, monkeypatch):
    pipeline(1)

    used = []

    def broken(*args, **kwargs):
        used.append(1)
        raise RuntimeError("simulated failure")

    monkeypatch.setattr(warehouse, "write_state", broken)
    monkeypatch.setattr(module, "write_state", broken, raising=False)
    error = None
    try:
        pipeline(2)
    except RuntimeError as e:
        error = e  # keeps the frame of run(), so a connection left open stays open
    if not used:
        return  # the watermark is saved with other SQL: nothing to break here
    assert error is not None, "Saving the watermark failed, but run() returned normally. Raise the error again after ROLLBACK."
    rows = None
    try:
        rows = pipeline.query("SELECT count(*) FROM bookings")[0][0]
    except duckdb.Error:
        pass
    assert rows is not None, "The database is still open after a failed run. Close the connection in finally."
    assert rows == 500, "Saving the watermark failed, but the new rows stayed. Put both in one transaction."


def test_refuses_an_empty_id_list(pipeline, monkeypatch):
    pipeline(1)
    real = Handler.route

    def no_ids(self, path, params):
        return (200, {"ids": []}) if path == "/v2/bookings/ids" else real(self, path, params)

    monkeypatch.setattr(Handler, "route", no_ids)
    refused = False
    try:
        pipeline(2)
    except ValueError:
        refused = True
    assert refused, "An empty id list means a broken extract. Raise ValueError before you change the table."
    rows = pipeline.query("SELECT count(*), count(*) FILTER (WHERE is_deleted) FROM bookings")[0]
    assert rows == (500, 0), "The id list was empty, but the table changed. Check the list before the transaction."


def test_running_a_day_twice(pipeline):
    for day in (1, 2, 3):
        pipeline(day)
    once = pipeline.query("SELECT id, status, updated_at, is_deleted FROM bookings ORDER BY id")
    pipeline(3)
    assert pipeline.query("SELECT id, status, updated_at, is_deleted FROM bookings ORDER BY id") == once, "Running day 3 again changed the table."
