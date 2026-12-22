import duckdb
import pytest
from dlt.pipeline.exceptions import PipelineStepFailed

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage7.dlt_contract")
NEW = {r["id"]: r for r in load_day(4)[-20:]}


def prepare(tmp_path):
    def run(rows):
        call(module.load_bookings, rows, str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))

    stopped = False
    try:
        run(load_day(3))
    except PipelineStepFailed:
        stopped = True
    assert not stopped, "The first load was stopped. Set tables to evolve, so dlt may create the table."
    run.query = lambda sql: duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True).execute(sql).fetchall()
    return run


def test_new_columns_are_allowed(tmp_path):
    load = prepare(tmp_path)
    stopped = False
    try:
        load([NEW[571], NEW[575]])
    except PipelineStepFailed:
        stopped = True
    assert not stopped, "A new column stopped the load. Set columns to evolve."
    assert load.query("SELECT channel FROM raw.bookings WHERE id = 571") == [("app",)], "Booking 571 should have channel = app."


def test_changed_type_stops_the_load(tmp_path):
    load = prepare(tmp_path)
    with pytest.raises(PipelineStepFailed):
        load([NEW[577]])
        pytest.fail("Booking 577 has the amount n/a, but the load did not stop. Set data_type to freeze.")
    names = {r[0] for r in load.query("SELECT column_name FROM information_schema.columns WHERE table_name = 'bookings'")}
    assert "amount__v_text" not in names, "dlt made an amount__v_text column. Set data_type to freeze."
