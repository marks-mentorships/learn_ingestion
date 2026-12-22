import json
import os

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
        pytest.fail("`rows` raised an error, but land_rows hid it. Let it go up.")
    assert not path.exists(), "The rows stopped halfway, but the file is there. Write to a .tmp file first."


def test_failed_run_keeps_the_old_file(tmp_path):
    path = tmp_path / "bookings.jsonl"
    path.write_text("old\n")
    with pytest.raises(ConnectionError):
        call(module.land_rows, broken_rows(), path)
    assert path.read_text() == "old\n", "A failed run changed the old file. Replace it only at the end with os.replace()."


def test_moves_the_tmp_file(tmp_path, monkeypatch):
    path, moved = tmp_path / "bookings.jsonl", []
    for name in ("replace", "rename"):
        real = getattr(os, name)
        spy = lambda src, dst, real=real, **kw: (moved.append((str(src), str(dst))), real(src, dst, **kw))[1]
        monkeypatch.setattr(os, name, spy)
        if getattr(module, name, None) is real:  # from os import replace
            monkeypatch.setattr(module, name, spy)
    call(module.land_rows, iter(ROWS), path)
    assert moved == [(f"{path}.tmp", str(path))], "Write to bookings.jsonl.tmp, then move that file to `path` with os.replace."
