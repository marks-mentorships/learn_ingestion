import json

import pytest

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage2.land_raw")
ROWS = load_day(1)[:25]


def broken_rows():
    yield from ROWS[:10]
    raise ConnectionError("the API stopped answering")


def test_writes_one_object_per_line(tmp_path):
    path = tmp_path / "raw" / "bookings.jsonl"
    count = call(module.land_rows, iter(ROWS), path)
    assert path.exists(), "The file does not exist. Create the folder and move the .tmp file to `path`."
    assert [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] == ROWS, "Write json.dumps(row) and a newline for each row."
    assert count == 25, "Return the number of rows you wrote."


def test_failed_run_leaves_no_file(tmp_path):
    path = tmp_path / "bookings.jsonl"
    with pytest.raises(ConnectionError):
        call(module.land_rows, broken_rows(), path)
    assert not path.exists(), "The rows stopped halfway, but the file is there. Write to a .tmp file first."


def test_failed_run_keeps_the_old_file(tmp_path):
    path = tmp_path / "bookings.jsonl"
    path.write_text("old\n")
    with pytest.raises(ConnectionError):
        call(module.land_rows, broken_rows(), path)
    assert path.read_text() == "old\n", "A failed run changed the old file. Replace it only at the end with os.replace()."
