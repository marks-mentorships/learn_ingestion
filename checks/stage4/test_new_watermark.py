from checks.conftest import call, load_exercise

module = load_exercise("stage4.new_watermark")
ROWS = [{"id": 1, "updated_at": "2020-01-10T08:00:00Z"}, {"id": 2, "updated_at": "2020-01-11T09:30:00Z"},
        {"id": 3, "updated_at": "2020-01-09T23:00:00Z"}]


def test_takes_the_newest_updated_at():
    got = call(module.new_watermark, ROWS, "2020-01-08T00:00:00Z")
    assert got == "2020-01-11T09:30:00Z", f"Got {got!r}. Rows can come in any order: take the largest updated_at."


def test_first_run():
    assert call(module.new_watermark, ROWS, None) == "2020-01-11T09:30:00Z", "previous is None on the first run."


def test_no_rows_keeps_the_old_one():
    assert call(module.new_watermark, [], "2020-01-08T00:00:00Z") == "2020-01-08T00:00:00Z", "No new rows: keep previous."
    assert call(module.new_watermark, [], None) is None, "No rows and no previous value: return None."


def test_never_moves_back():
    got = call(module.new_watermark, ROWS, "2020-01-12T00:00:00Z")
    assert got == "2020-01-12T00:00:00Z", f"previous was newer than every row, but you returned {got!r}."
