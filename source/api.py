"""The booking app's API, as a small local server. Standard library only, no internet.

    python -m source.api                 # day 1 on http://127.0.0.1:8765
    python -m source.api --day 2         # the source one day later
    python -m source.api --flaky         # every 4th request fails with 503, every 7th with 429
    python -m source.api --busy          # a new booking arrives after each /bookings page

GET /health                     {"status": "ok", "day": 1, "bookings": 500}
GET /bookings                   page numbers, newest first: ?page=1&per_page=50 (max 100)
GET /v2/bookings                needs "Authorization: Bearer learn-key". Cursor pages, oldest change first:
                                ?limit=50 (max 100) &cursor=... &updated_since=... &updated_until=...
GET /v2/bookings/ids            needs the key. Every id that exists now: {"ids": [...]}
"""

import argparse
import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

DATA = Path(__file__).resolve().parent.parent / "data" / "api"
API_KEY = "learn-key"
PORT = 8765


class BadRequest(Exception):
    pass


def load_day(day: int) -> list[dict]:
    return json.loads((DATA / f"day{day}.json").read_text(encoding="utf-8"))


def _number(params: dict, name: str, default: int, top: int | None = None) -> int:
    try:
        value = int(params.get(name, default))
    except ValueError:
        raise BadRequest(f"{name} must be a whole number") from None
    if value < 1:
        raise BadRequest(f"{name} must be 1 or more")
    return min(value, top) if top else value


class BookingServer(ThreadingHTTPServer):
    """`requests` logs every call except /health. `faults` maps a request number (from 1) to
    (status, headers), so failures depend on the count and never on the clock."""

    daemon_threads = True

    def __init__(self, port: int = 0, day: int = 1, faults: dict | None = None, flaky: bool = False,
                 busy: bool = False, max_requests: int | None = None):
        super().__init__(("127.0.0.1", port), Handler)
        self.faults, self.flaky, self.busy, self.max_requests = dict(faults or {}), flaky, busy, max_requests
        self.requests: list[dict] = []
        self.lock = threading.Lock()
        self.set_day(day)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_address[1]}"

    def set_day(self, day: int) -> None:
        self.day, self.rows = day, load_day(day)

    def add_arrival(self) -> None:
        """--busy: one more booking, so later page numbers shift by one row."""
        newest = max(self.rows, key=lambda r: r["id"])
        stamp = f"2020-01-31T00:00:{len(self.rows) % 60:02d}Z"
        self.rows.append({**newest, "id": newest["id"] + 1, "created_at": stamp, "updated_at": stamp})

    def fault_for(self, number: int):
        if number in self.faults:
            return self.faults[number]
        if self.flaky and number % 7 == 0:
            return 429, {"Retry-After": "1"}
        if self.flaky and number % 4 == 0:
            return 503, {}
        return None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):  # quiet: the server shares a terminal with the learner's work
        pass

    def reply(self, status: int, body: dict, headers: dict | None = None) -> None:
        payload = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        server: BookingServer = self.server
        url = urlsplit(self.path)
        params = dict(parse_qsl(url.query))
        if url.path == "/health":
            return self.reply(200, {"status": "ok", "day": server.day, "bookings": len(server.rows)})
        with server.lock:
            entry = {"path": url.path, "params": params, "headers": dict(self.headers), "status": 200}
            server.requests.append(entry)
            number = len(server.requests)
            if server.max_requests and number > server.max_requests:
                status, body, headers = 400, {"error": "request limit reached"}, {"X-Request-Limit": "reached"}
            elif fault := server.fault_for(number):
                status, headers = fault
                body = {"error": f"simulated {status}"}
            else:
                headers = {}
                try:
                    status, body = self.route(url.path, params)
                except BadRequest as e:
                    status, body = 400, {"error": str(e)}
            entry["status"] = status
        self.reply(status, body, headers)

    def route(self, path: str, params: dict) -> tuple[int, dict]:
        rows = self.server.rows
        if path == "/bookings":
            page, per_page = _number(params, "page", 1), _number(params, "per_page", 50, top=100)
            newest = sorted(rows, key=lambda r: (r["created_at"], r["id"]), reverse=True)
            body = {"data": newest[(page - 1) * per_page: page * per_page], "page": page, "per_page": per_page,
                    "total": len(rows), "total_pages": -(-len(rows) // per_page)}
            if self.server.busy:
                self.server.add_arrival()
            return 200, body
        if path not in ("/v2/bookings", "/v2/bookings/ids"):
            return 404, {"error": f"no such path: {path}"}
        if self.headers.get("Authorization") != f"Bearer {API_KEY}":
            return 401, {"error": "missing or wrong API key"}
        if path == "/v2/bookings/ids":
            return 200, {"ids": sorted(r["id"] for r in rows)}

        limit = _number(params, "limit", 50, top=100)
        since, until = params.get("updated_since", ""), params.get("updated_until", "9999")
        after = ("", 0)
        if params.get("cursor"):
            try:
                stamp, _, last_id = base64.urlsafe_b64decode(params["cursor"]).decode().partition("|")
                after = (stamp, int(last_id))
            except ValueError:
                raise BadRequest("cursor is not valid: send back next_cursor unchanged") from None
        match = sorted((r for r in rows if since <= r["updated_at"] < until and (r["updated_at"], r["id"]) > after),
                       key=lambda r: (r["updated_at"], r["id"]))
        page = match[:limit]
        cursor = None
        if len(match) > limit:
            cursor = base64.urlsafe_b64encode(f"{page[-1]['updated_at']}|{page[-1]['id']}".encode()).decode()
        return 200, {"data": page, "next_cursor": cursor}


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m source.api")
    parser.add_argument("--day", type=int, choices=(1, 2, 3, 4), default=1)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--flaky", action="store_true")
    parser.add_argument("--busy", action="store_true")
    args = parser.parse_args()
    try:
        server = BookingServer(args.port, args.day, flaky=args.flaky, busy=args.busy)
    except OSError as e:
        raise SystemExit(f"Could not use port {args.port}: {e}. Stop the other program or pass --port 8766.")
    print(f"Booking API, day {args.day}: {server.url}  (Ctrl + C stops it)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
