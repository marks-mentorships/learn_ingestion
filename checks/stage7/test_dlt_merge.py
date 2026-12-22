import duckdb

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage7.dlt_merge")
CHANGES = [r for r in load_day(2) if r["updated_at"] >= "2020-01-10T23:59:30Z"]


def load(tmp_path, rows):
    call(module.load_bookings, rows, str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))
    assert (tmp_path / "pipelines" / "bookings_merge").is_dir(), "Pass pipeline_name=\"bookings_merge\" and pipelines_dir=pipelines_dir to dlt.pipeline."
    with duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True) as conn:
        return conn.execute("SELECT id, status FROM raw.bookings").fetchall()


def test_merges_changes(tmp_path):
    load(tmp_path, load_day(1))
    rows = load(tmp_path, CHANGES)
    assert len(rows) == 540, f"After the changes there are {len(rows)} rows, expected 540. Use merge with primary_key=\"id\"."
    assert dict(rows)[401] == "cancelled", "Booking 401 should have its new status."


def test_safe_to_repeat(tmp_path):
    load(tmp_path, load_day(1))
    load(tmp_path, CHANGES)
    assert len(load(tmp_path, CHANGES)) == 540, "Loading the same changes twice should still give 540 rows."
