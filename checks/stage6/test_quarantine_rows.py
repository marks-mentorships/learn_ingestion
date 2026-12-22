from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage6.quarantine_rows")
ROWS = load_day(4)[-20:]


def prepare():
    out = call(module.split_rows, ROWS)
    assert isinstance(out, tuple) and len(out) == 2, "Return two lists: good, bad."
    return out


def test_every_row_goes_somewhere():
    result = prepare()
    good, bad = result
    assert len(good) + len(bad) == 20, f"20 rows came in, {len(good)} good and {len(bad)} bad came out. Never drop a row silently."
    assert sorted(b["row"]["id"] for b in bad) == [577, 583, 588], "Bookings 577, 583 and 588 are bad."


def test_reasons():
    result = prepare()
    reasons = {b["row"]["id"]: b.get("reason", "") for b in result[1]}
    assert "amount" in reasons.get(577, "") and "listing_id" in reasons.get(583, ""), "The reason should name the field: amount or listing_id."


def test_good_amounts_are_numbers():
    result = prepare()
    amounts = {r["id"]: r["amount"] for r in result[0]}
    assert all(type(a) is int for a in amounts.values()), "Every good amount should be an int. Booking 575 sends it as text."


def test_input_is_not_changed():
    result = prepare()
    assert isinstance(ROWS[4]["amount"], str), "You changed the input rows. Build a new dict: {**row, \"amount\": amount}."
