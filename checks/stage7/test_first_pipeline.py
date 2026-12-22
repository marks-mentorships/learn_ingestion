import duckdb

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage7.first_pipeline")


def load(tmp_path, day):
    call(module.load_bookings, load_day(day), str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))
    assert (tmp_path / "pipelines" / "bookings").is_dir(), "Pass pipeline_name=\"bookings\" and pipelines_dir=pipelines_dir to dlt.pipeline."
    return duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True)


def test_loads_the_bookings(tmp_path):
    with load(tmp_path, 1) as conn:
        tables = {r[0] for r in conn.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'raw'").fetchall()}
        assert "bookings" in tables, f"Schema raw has {sorted(tables)}. Use dataset_name=\"raw\" and table_name=\"bookings\"."
        assert conn.execute("SELECT count(*) FROM raw.bookings").fetchone()[0] == 500, "raw.bookings should have 500 rows."


def test_nested_list_gets_its_own_table(tmp_path):
    with load(tmp_path, 1) as conn:
        n = conn.execute("""SELECT count(*) FROM raw.bookings__extras e JOIN raw.bookings b
                            ON e._dlt_parent_id = b._dlt_id""").fetchone()[0]
    assert n == 420, f"raw.bookings__extras has {n} rows with a parent, expected 420. Pass the rows as they are."


def test_second_run_replaces(tmp_path):
    load(tmp_path, 1).close()
    with load(tmp_path, 3) as conn:
        n = conn.execute("SELECT count(*) FROM raw.bookings").fetchone()[0]
    assert n == 567, f"After day 1 and day 3 there are {n} rows, expected 567. Use write_disposition=\"replace\"."
