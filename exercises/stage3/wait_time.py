"""Exercise: how long to wait before the next try.

TASK: write wait_seconds(attempt, retry_after, base, cap).
- attempt is 1 after the first failure, 2 after the second, and so on.
- Without retry_after: wait `base` seconds after attempt 1 and double it each time
  (1, 2, 4, 8, ...), but never more than `cap`.
- With retry_after: the server sent the header Retry-After, for example "7".
  Return that number, even if it is above `cap`. The header is text.
"""


def wait_seconds(attempt: int, retry_after: str | None = None, base: float = 1.0, cap: float = 30.0) -> float:
    # TODO
    raise NotImplementedError
