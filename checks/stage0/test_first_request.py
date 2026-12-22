from checks.conftest import load_exercise

module = load_exercise("stage0.first_request")


def check(api, name, expected):
    value = getattr(module, name, None)
    assert value is not None, f"{name} is still None. Run the curl command for it and write down what you see."
    assert value == expected, f"{name} is {value!r}. That is not what the API sends on day 1."


def test_api_status(api):
    check(api, "API_STATUS", "ok")


def test_booking_count(api):
    check(api, "BOOKING_COUNT", len(api(day=1).rows))


def test_total_pages(api):
    check(api, "TOTAL_PAGES", 10)


def test_status_without_key(api):
    check(api, "STATUS_WITHOUT_KEY", 401)
