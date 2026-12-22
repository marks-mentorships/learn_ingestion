from checks.conftest import call, load_exercise

module = load_exercise("stage3.should_retry")


def test_retries_temporary_failures():
    wrong = [s for s in (429, 500, 502, 503, 504) if call(module.should_retry, s) is not True]
    assert not wrong, f"These can work a moment later, so return True: {wrong}"


def test_does_not_retry_our_mistakes():
    wrong = [s for s in (400, 401, 403, 404, 422) if call(module.should_retry, s) is not False]
    assert not wrong, f"Sending the same request again cannot fix these, so return False: {wrong}"


def test_does_not_retry_success():
    assert call(module.should_retry, 200) is False, "200 is a success. Return False."
