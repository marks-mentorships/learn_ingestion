from checks.conftest import call, load_exercise

module = load_exercise("stage4.state_table")


def test_unknown_stream_is_none(conn):
    assert call(module.read_state, conn, "bookings") is None, "Before the first load there is no state. Return None."


def test_read_returns_what_was_written(conn):
    call(module.write_state, conn, "bookings", "2020-01-10T23:59:30Z")
    assert call(module.read_state, conn, "bookings") == "2020-01-10T23:59:30Z", "read_state should return the saved value."


def test_second_write_replaces_the_first(conn):
    for value in ("2020-01-10T23:59:30Z", "2020-01-11T22:20:00Z"):
        call(module.write_state, conn, "bookings", value)
    assert call(module.read_state, conn, "bookings") == "2020-01-11T22:20:00Z", "read_state should return the newest value."
    assert conn.execute("SELECT count(*) FROM _ingest_state").fetchone()[0] == 1, "Keep one row per stream. Use INSERT OR REPLACE."


def test_streams_do_not_mix(conn):
    call(module.write_state, conn, "bookings", "a")
    call(module.write_state, conn, "payments", "b")
    got = [call(module.read_state, conn, s) for s in ("bookings", "payments")]
    assert got == ["a", "b"], "Each stream has its own row. Filter on stream."
