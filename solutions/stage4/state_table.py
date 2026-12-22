CREATE_STATE = """
CREATE TABLE IF NOT EXISTS _ingest_state (
    stream VARCHAR PRIMARY KEY,
    cursor_value VARCHAR NOT NULL
)
"""


def read_state(conn, stream: str) -> str | None:
    conn.execute(CREATE_STATE)
    row = conn.execute("SELECT cursor_value FROM _ingest_state WHERE stream = ?", [stream]).fetchone()
    return row[0] if row else None


def write_state(conn, stream: str, cursor_value: str) -> None:
    conn.execute(CREATE_STATE)
    conn.execute("INSERT OR REPLACE INTO _ingest_state VALUES (?, ?)", [stream, cursor_value])
