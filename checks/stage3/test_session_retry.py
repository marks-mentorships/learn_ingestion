import requests

from checks.conftest import call, load_exercise

module = load_exercise("stage3.session_retry")


def retry_for(url):
    session = call(module.make_session)
    assert isinstance(session, requests.Session), "Return a requests.Session."
    return session.get_adapter(url).max_retries


def test_policy():
    for url in ("http://example.com", "https://example.com"):
        retry = retry_for(url)
        assert retry.total == 5, f"{url} has total={retry.total}, expected 5. Mount the adapter on http:// and https://."
        assert set(retry.status_forcelist or ()) == {429, 500, 502, 503, 504}, "status_forcelist should be 429, 500, 502, 503 and 504."
        assert retry.backoff_factor == 0.5, "Set backoff_factor=0.5."


def test_only_get_is_retried():
    assert {m.upper() for m in retry_for("http://example.com").allowed_methods or ()} == {"GET"}, "Set allowed_methods=[\"GET\"]."


def test_survives_a_failure(api):
    server = api(faults={1: (503, {})})
    response = call(module.make_session).get(f"{server.url}/bookings", timeout=10)
    assert response.status_code == 200 and len(server.requests) == 2, "One 503 should be retried by the session itself."
