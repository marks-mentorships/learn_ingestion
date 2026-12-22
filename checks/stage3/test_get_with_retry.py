import pytest
import requests

from checks.conftest import call, load_exercise

module = load_exercise("stage3.get_with_retry")
DOWN = (503, {})


def test_success_needs_no_wait(api, sleeps, timeouts):
    server = api()
    body = call(module.get_json, f"{server.url}/bookings", {"per_page": 5}, sleep=sleeps.append)
    assert len(body["data"]) == 5 and sleeps == [], "A 200 should return the JSON body right away."
    assert None not in timeouts, "Pass timeout=10. Without it, requests can wait forever."


def test_retries_until_it_works(api, sleeps):
    server = api(faults={1: DOWN, 2: DOWN})
    body = call(module.get_json, f"{server.url}/bookings", sleep=sleeps.append)
    assert body and body["total"] == 500, "After two 503 answers the third request works. Return its body."
    assert sleeps == [1, 2], f"You waited {sleeps}, expected [1, 2]. Call sleep(wait_seconds(attempt)) between tries."


def test_waits_as_long_as_the_server_says(api, sleeps):
    server = api(faults={1: (429, {"Retry-After": "3"})})
    call(module.get_json, f"{server.url}/bookings", sleep=sleeps.append)
    assert sleeps == [3], f"The 429 said Retry-After: 3, but you waited {sleeps}."


def test_does_not_retry_a_bad_request(api, sleeps):
    server = api()
    with pytest.raises(requests.HTTPError):
        call(module.get_json, f"{server.url}/bookings", {"page": "x"}, sleep=sleeps.append)
        pytest.fail("The API answered 400 and no error was raised. Call raise_for_status().")
    assert len(server.requests) == 1 and sleeps == [], "A 400 is our mistake. Raise at once, with no retry."


def test_gives_up(api, sleeps):
    server = api(faults={n: DOWN for n in range(1, 50)})
    with pytest.raises(requests.HTTPError):
        call(module.get_json, f"{server.url}/bookings", max_attempts=4, sleep=sleeps.append)
        pytest.fail("The API never recovered, but no error was raised. Call raise_for_status() on the last answer.")
    assert len(server.requests) == 4, f"max_attempts=4, but you sent {len(server.requests)} requests."
    assert len(sleeps) == 3, f"You slept {len(sleeps)} times. Do not sleep after the last attempt."


@pytest.mark.parametrize("error", [requests.ConnectionError, requests.ReadTimeout])
def test_retries_a_lost_connection(api, sleeps, monkeypatch, error):
    server = api()
    real, tries = requests.Session.request, []

    def flaky(self, method, url, **kwargs):
        tries.append(url)
        if len(tries) == 1:
            raise error("no answer")
        return real(self, method, url, **kwargs)

    monkeypatch.setattr(requests.Session, "request", flaky)
    body = None
    try:
        body = call(module.get_json, f"{server.url}/bookings", sleep=sleeps.append)
    except requests.RequestException:
        pass
    if body is None:
        pytest.fail("One request got no answer and your code gave up. Catch requests.ConnectionError and requests.Timeout, then try again.")
    assert body["total"] == 500 and sleeps == [1], "After a lost connection, wait and try again."


def test_gives_up_on_a_lost_connection(sleeps, monkeypatch):
    def down(self, method, url, **kwargs):
        raise requests.ConnectionError("no answer")

    monkeypatch.setattr(requests.Session, "request", down)
    with pytest.raises(requests.ConnectionError):
        call(module.get_json, "http://127.0.0.1:1/bookings", max_attempts=3, sleep=sleeps.append)
        pytest.fail("The connection never came back, but no error was raised. Raise it again after the last try.")
    assert sleeps == [1, 2], f"3 tries need 2 waits, 1 and 2 seconds. You waited {sleeps}."
