"""Exercise: decide which answers are worth a second try.

TASK: write should_retry(status). `status` is an HTTP status code.
- Return True for 429, 500, 502, 503 and 504: the same request can work a moment later.
- Return False for every other status.
"""


def should_retry(status: int) -> bool:
    # TODO
    raise NotImplementedError
