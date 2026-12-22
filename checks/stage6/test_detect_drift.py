from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage6.detect_drift")
ROWS = {r["id"]: r for r in load_day(4)}
EXPECTED = {name: type(value) for name, value in ROWS[44].items()}


def test_no_drift():
    got = call(module.compare_shape, EXPECTED, ROWS[45])
    assert got == {"added": [], "missing": [], "changed": []}, f"Booking 45 has the expected shape, but you returned {got}."


def test_added_and_missing():
    got = call(module.compare_shape, EXPECTED, ROWS[571])
    assert (got or {}).get("added") == ["channel", "night_count"], "Booking 571 has two new fields: channel and night_count, sorted."
    assert got.get("missing") == ["nights"], "Booking 571 no longer has nights."


def test_changed_type():
    got = call(module.compare_shape, EXPECTED, ROWS[575])
    assert (got or {}).get("changed") == ["amount"], "Booking 575 sends amount as text. Only amount changed its type."


def test_empty_value_is_not_a_change():
    got = call(module.compare_shape, EXPECTED, ROWS[583])
    assert (got or {}).get("changed") == [], "listing_id is None in booking 583. An empty value is not a new type."
