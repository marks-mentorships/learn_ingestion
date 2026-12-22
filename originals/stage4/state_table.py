"""Exercise: remember the watermark between runs.

TASK: write two functions that use the table _ingest_state(stream, cursor_value).
- read_state(conn, stream): return the saved value, or None if there is none yet.
- write_state(conn, stream, cursor_value): save it. One row per stream: a new value
  replaces the old one.
Run CREATE_STATE first in both, so they also work on an empty database.
"""

CREATE_STATE = """
CREATE TABLE IF NOT EXISTS _ingest_state (
    stream VARCHAR PRIMARY KEY,
    cursor_value VARCHAR NOT NULL
)
"""


def read_state(conn, stream: str) -> str | None:
    # TODO
    raise NotImplementedError


def write_state(conn, stream: str, cursor_value: str) -> None:
    # TODO
    raise NotImplementedError
