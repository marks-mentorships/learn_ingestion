from checks.conftest import call, load_exercise

module = load_exercise("stage3.wait_time")


def test_doubles_each_time():
    got = [call(module.wait_seconds, n) for n in (1, 2, 3, 4)]
    assert got == [1, 2, 4, 8], f"Attempts 1 to 4 wait {got}, expected [1, 2, 4, 8]."


def test_uses_base():
    assert call(module.wait_seconds, 3, base=0.5) == 2, "Attempt 3 with base=0.5 is 0.5 * 2 * 2 = 2 seconds."


def test_stops_at_the_cap():
    assert call(module.wait_seconds, 10) == 30, "Attempt 10 would be 512 seconds. Never wait longer than cap."


def test_obeys_retry_after():
    got = [call(module.wait_seconds, 1, retry_after=v) for v in ("7", "45", "0")]
    assert got == [7, 45, 0], f"Retry-After of 7, 45 and 0 gave {got}. The server decides: use its number, even above the cap."
