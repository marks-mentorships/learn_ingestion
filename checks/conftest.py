"""Shared fixtures for the exercise checks. Everything is local: a fresh API on a free port,
a fresh DuckDB per test, no sleeping and a time limit, so a wrong loop fails instead of hanging."""

import importlib
import os
import signal
import sys
import threading

import duckdb
import pytest
import requests

from source.api import API_KEY, BookingServer

os.environ["RUNTIME__DLTHUB_TELEMETRY"] = "false"
os.environ["RUNTIME__LOG_LEVEL"] = "CRITICAL"
sys.dont_write_bytecode = True

TIME_LIMIT = 20  # seconds per test
MAX_REQUESTS = 60  # per API server; no correct solution needs more than 25


def load_exercise(name: str):
    """`load_exercise("stage1.load_csv_raw")` imports the learner's file."""
    return importlib.import_module(f"exercises.{name}")


def call(func, *args, **kwargs):
    """Call a learner's function; an unwritten one gives a clear message. Generators are not started."""
    try:
        return func(*args, **kwargs)
    except NotImplementedError:
        pass  # fail below, outside the except: a chained error would hide the message
    pytest.fail(f"{func.__name__}() is not written yet. Replace the raise line with your code.")


def run_sql(conn, module, name: str):
    """Run the SQL constant `name` of an exercise and show DuckDB's own error when it fails."""
    sql = getattr(module, name, "")
    body = "\n".join(line for line in sql.splitlines() if not line.strip().startswith("--"))
    if not body.strip():
        pytest.fail(f"{name} is empty. Write your SQL between the triple quotes.")
    try:
        return conn.execute(sql)
    except duckdb.Error as e:
        problem = str(e).splitlines()[0]
    pytest.fail(f"{name} failed: {problem}")


@pytest.fixture(autouse=True)
def time_limit():
    def stop(signum, frame):
        pytest.fail(f"Stopped after {TIME_LIMIT} seconds. Look for a loop that never ends, or a real sleep.")

    old = signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, TIME_LIMIT, 1)
    yield
    signal.setitimer(signal.ITIMER_REAL, 0)
    signal.signal(signal.SIGALRM, old)


@pytest.fixture(autouse=True)
def api_key(monkeypatch):
    monkeypatch.setenv("BOOKINGS_API_KEY", API_KEY)


@pytest.fixture(autouse=True)
def timeouts(monkeypatch):
    """Every request made in the test process, as the timeout it was given."""
    seen = []
    real = requests.Session.request

    def spy(self, method, url, **kwargs):
        seen.append(kwargs.get("timeout"))
        response = real(self, method, url, **kwargs)
        if "X-Request-Limit" in response.headers:
            pytest.fail(f"Your code sent more than {MAX_REQUESTS} requests. Look for a loop that does not stop or does not move on.")
        return response

    monkeypatch.setattr(requests.Session, "request", spy)
    return seen


@pytest.fixture
def api():
    """`server = api(day=1, faults={1: (503, {})})` starts a server on a free port."""
    servers = []

    def start(**kwargs):
        server = BookingServer(max_requests=MAX_REQUESTS, **kwargs)
        threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        servers.append(server)
        return server

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


@pytest.fixture
def conn():
    connection = duckdb.connect()
    connection.execute("SET TimeZone = 'Asia/Ho_Chi_Minh'")  # so a careless cast fails on every machine
    yield connection
    connection.close()


@pytest.fixture
def sleeps():
    """A fake sleep: pass `sleeps.append` where the exercise takes `sleep`."""
    return []
