from pathlib import Path

import pytest

from checks.conftest import call, load_exercise

module = load_exercise("stage2.api_key")


def test_header_uses_the_variable(monkeypatch):
    monkeypatch.setenv("BOOKINGS_API_KEY", "another-key")
    assert call(module.auth_headers) == {"Authorization": "Bearer another-key"}, "Read the key from BOOKINGS_API_KEY and send Bearer <key>."


def test_missing_key_is_explained(monkeypatch):
    monkeypatch.delenv("BOOKINGS_API_KEY")
    with pytest.raises(RuntimeError) as error:
        call(module.auth_headers)
        pytest.fail("Without BOOKINGS_API_KEY, raise a RuntimeError.")
    assert "BOOKINGS_API_KEY" in str(error.value), "Name the variable BOOKINGS_API_KEY in the error message."


def test_counts_the_bookings(api):
    server = api()
    assert call(module.count_bookings, server.url) == 500, "GET /v2/bookings/ids with your headers and count the ids."


def test_key_is_not_in_the_code():
    assert "learn-key" not in Path(module.__file__).read_text(), "Do not write the key in the file. Read it from the environment."
