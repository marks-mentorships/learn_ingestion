# Learn data ingestion: design record

The design of the `ingestion-learn` course: what each item teaches, what the learner reads, and how each exercise is checked. Builders work from this file. `CLAUDE.md` holds the writing and file rules.

**Status.** Everything in a code block with a `file=` path was run on 2026-12-22 on macOS with the pinned versions: 146 checks pass on the reference solutions on Python 3.11 to 3.14, and every exercise fails on its untouched scaffold. The checks also pass with all outside network traffic blocked. The engine is installed as a git dependency (tag `v0.1.1`). Not tested: WSL.

## 1. The course in short

- 9 stages, 56 items: 19 lessons and 37 exercises.
- **Learner:** knows SQL (joins, window functions) and Python (functions, dicts, loops, generators at reading level). Finished the terminal, git, SQL and Python courses or knows as much.
- **After the course:** can write and explain a pipeline that pulls from an API, survives failures, loads only changes, can run twice without harm, reacts to schema drift, and can build the same thing with dlt.
- **Story.** The homestay booking app from the learn-data comic. An is the first analyst, Tuan built the app and owns its API, Linh is the founder who asks for numbers. An must get the bookings into the warehouse every day.
- **No internet, no Docker, no account.** The source is a small HTTP server in the repo.

## 2. Pinned tools

| Package | Version | Why |
| --- | --- | --- |
| Python | 3.11 to 3.14 | dlt 1.33.0 declares `<3.15,>=3.10`, duckdb 2.0.1 declares `>=3.11` |
| `dlt[duckdb]` | 1.33.0 | Stage 7 |
| `duckdb` | 2.0.1 | the warehouse |
| `requests` | 2.34.2 | HTTP. It brings urllib3 2.8.1 |
| `pytest` | 9.2.0 | the checks (the engine needs `>=8`) |

`pyproject.toml`: `requires-python = ">=3.11,<3.15"`, dependencies `learn-engine @ git+https://github.com/marks-mentorships/learn_engine@v0.1.2`, `dlt[duckdb]==1.33.0`, `duckdb==2.0.1`, `requests==2.34.2`, `pytest==9.2.0`. Script: `ingestion-learn = "cli.main:app"`. Packages to include: `cli*`, `source*`. pytest `testpaths = ["tests"]`, `pythonpath = ["."]`. Commit `uv.lock`.

dlt does not declare support for Python 3.15, so every setup text says `uv venv --python 3.13`. (On 3.15 the packages do install and the checks pass, but nobody promises that it stays so.)

**Prerequisites** (`requires:` in `curriculum.yaml`, read by `ingestion-learn doctor`): Python 3.11 or newer, `uv`, `curl`, and port 8765 free. The port is only for the learner's own runs. The checks use a free port each time. Docker is not needed.

## 3. Files

```
source/__init__.py     empty
source/generate.py     builds data/. Run once by an author, output committed
source/api.py          the booking API (standard library)
source/client.py       finished client for stages 4 and later
source/warehouse.py    connect, upsert, state helpers, and a query command
data/api/day1..4.json  what the API holds on each day
data/files/            listings.csv and three payments_<date>.jsonl
.dlt/config.toml       turns dlt telemetry off
originals/stageN/      the scaffolds. exercises/stageN/ starts as an exact copy
solutions/stageN/      the reference solutions
checks/conftest.py     fixtures: API, DuckDB, time limit, request limit
checks/stageN/         one check file per exercise
tests/                 test_engine_smoke.py from the engine's course template
work/                  made by the learner's own runs. In .gitignore
```

**Build order.** The shared files (everything outside the `stageN/` folders) land first. Then stages can be built in parallel, because no exercise uses another exercise's file or output.

**Copy the code out of this file.** Every block marked `file=` is a complete file. From the repo root:

```bash
python - <<'PY'
import re
from pathlib import Path
text = Path("SPEC.md").read_text(encoding="utf-8")
for path, body in re.findall(r"^```\w+ file=(\S+)\n(.*?)^```$", text, re.S | re.M):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(body, encoding="utf-8")
PY
touch source/__init__.py
rm -rf exercises && cp -R originals exercises
python -m source.generate
```

The rest comes from the engine's template (`learn_engine/src/learn_engine/template`): `cli/`, `build_lessons.py`, `GLOSSARY.md`, `LICENSE`, `gitignore`, the CI workflow and `tests/test_engine_smoke.py`. That test runs every exercise through the real CLI, first the scaffold (must fail), then the solution (must pass). Add `work/` and `certificate.html` to `.gitignore`. Leave out the template's `verifier/` folder.

## 4. The dataset

All of it is invented, set in January 2020, and seeded (`random.Random(44)`, using only `.random()`, which gives the same numbers on every Python version). Times are UTC text, `2020-01-04T09:30:00Z`. Amounts are whole VND.

### Bookings (the API)

Fields: `id`, `user_id` (1 to 60), `listing_id` (1 to 12), `status` (`paid`, `pending`, `cancelled`), `nights`, `amount`, `contact` (an object: `country`, `language`), `extras` (a list of `{code, price}`), `created_at`, `updated_at`.

A day is a full snapshot of the source at the end of that day.

| Day | Date | Bookings | Newest `updated_at` | What happened |
| --- | --- | --- | --- | --- |
| 1 | 2020-01-10 | 500 | `2020-01-10T23:59:30Z` | the start |
| 2 | 2020-01-11 | 540 | `2020-01-11T22:20:00Z` | 40 new, 25 changed |
| 3 | 2020-01-12 | 567 | `2020-01-12T22:00:00Z` | 30 new, 15 changed, 2 late, 3 deleted |
| 4 | 2020-01-13 | 587 | `2020-01-13T19:20:00Z` | 20 new, in a new shape |

Planted on purpose, each for one lesson:

| Where | What | Catches |
| --- | --- | --- |
| booking 44 | user 5, listing 2, 2020-01-04, paid, 1240000 | the booking from the comic, used in examples |
| 500 rows | an exact multiple of 50 and 100 | loops that stop on "the page is not full" ask one page too many (allowed) |
| bookings 498, 499, 500 | share the newest `updated_at` of day 1 | ties on the watermark |
| booking 501 | saved in that same second, seen only on day 2 | `>` instead of `>=` on the cursor |
| booking 401 | paid on day 1, cancelled on day 2 | updates that are missed |
| bookings 121, 122 | cancelled at 20:15 and 20:40 on day 2, visible only on day 3 | late rows. The watermark is 22:20, so a lookback of 3 hours finds both, 2 hours only 122 |
| bookings 77, 305, 460 | gone on day 3 | hard deletes |
| bookings 571 to 590 | `nights` renamed to `night_count`, `channel` added | drift |
| bookings 575, 580, 585, 590 | `amount` is text, such as `"2250000"` | a type change that can be repaired |
| bookings 577, 588 | `amount` is `"n/a"` | a type change that cannot |
| booking 583 | `listing_id` is null | an empty required field |

Rows with `updated_at` from the watermark on: 68 on day 2 (3 ties, 501, 39 new, 25 changed), 46 on day 3, 56 on day 3 with a lookback of 3 hours, 21 on day 4. `extras` holds 420 entries on day 1.

### Files

- `data/files/listings.csv`: 12 rows, separator `;`, columns `listing_id;name;city;district_code;commission_pct`. Typed by hand: `Hanio` and `12,5` (listing 2), codes with leading zeros (`002`, `088`), a comma inside a name (listing 5), `n/a` (listing 8), an empty commission (listing 12).
- `data/files/payments_2020-01-10.jsonl` (39 rows), `payments_2020-01-11.jsonl` (44), `payments_2020-01-12.jsonl` (36): 119 in total. One object per line: `payment_id`, `booking_id`, `amount`, `method` (an object: `type`, and `last4` for cards), `paid_at`.

## 5. The API

`python -m source.api` serves `http://127.0.0.1:8765`. Options: `--day 1..4`, `--port`, `--flaky` (every 4th request gets 503, every 7th gets 429 with `Retry-After: 1`), `--busy` (a new booking arrives after each `/bookings` page). Failures depend on the request count, never on the clock.

| Path | Answer |
| --- | --- |
| `GET /health` | `{"status": "ok", "day": 1, "bookings": 500}` |
| `GET /bookings?page=1&per_page=50` | page numbers, newest first, `per_page` up to 100: `data`, `page`, `per_page`, `total`, `total_pages` |
| `GET /v2/bookings?limit=50&cursor=...` | cursor pages, oldest change first, `limit` up to 100: `data`, `next_cursor` (null on the last page). Filters: `updated_since` (included) and `updated_until` (not included) |
| `GET /v2/bookings/ids` | `{"ids": [...]}`: every id that exists now |

`/v2` paths need `Authorization: Bearer learn-key`, else 401. A bad parameter gives 400, an unknown path 404.

## 6. How the checks work

**Verifier classes.** Only the engine's `LocalVerifier` (`verifier: local`). It checks the syntax of the exercise file and runs the item's `test:` file with pytest. The course needs no class of its own and no `verifier/` folder: SQL exercises are Python files with one SQL string, answers are Python constants, so one mechanism covers all 37 exercises.

**What every check does.** It imports the learner's file, calls the function (or runs the SQL) and looks at the result: rows in a fresh in-memory DuckDB, a file in a temp folder, or the requests the API received. It never reads the learner's code, with one exception: `api_key` checks that the key is not written in the file. It never touches `work/`, so a learner's own runs cannot break a check.

**Fixtures** (`checks/conftest.py`):

- `api(day=1, faults={2: (503, {})})` starts a server on a free port. `server.requests` lists what was asked, `server.set_day(2)` moves time on.
- `conn` is a fresh DuckDB with `TimeZone` set to `Asia/Ho_Chi_Minh`, so a wrong time zone cast fails on every machine and not only outside UTC.
- `sleeps` is a list. `sleep=sleeps.append` records waits, so nothing really sleeps.
- Every test stops after 20 seconds, and after 60 requests to one server, with a message about a loop that does not stop. The limits use `SIGALRM`, which Mac and Linux (so WSL) have and Windows itself does not.
- `BOOKINGS_API_KEY` is set. dlt telemetry is off.
- `call(func, ...)` turns `NotImplementedError` into "`name()` is not written yet".

**Two traps for check authors.** Never call the learner's code inside a pytest fixture: pytest reports that as ERROR, and the learner sees "collection error" and not the message. Never call `pytest.fail` inside an `except` block: the engine shows the first `E` line, which is then the original exception.

**Why scaffolds fail.** Function scaffolds raise `NotImplementedError`. SQL scaffolds hold only a comment, and `run_sql` fails on that. Constants are `None`. Two scaffolds run but give a wrong result, and their items say so. The smoke test proves it for all.

### Shared files


`source/generate.py`

```python file=source/generate.py
"""Build every fixture of the course. Run once, commit the output: python -m source.generate

Only random.Random(seed).random() is used, because its sequence is the same on every
Python version. choice(), shuffle() and randint() do not give that promise.
"""

import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

LISTINGS = [
    # listing_id, name, city, district_code, commission_pct (typed by hand in a sheet)
    (1, "Lotus House", "Hanoi", "001", "12.5"),
    (2, "Old Quarter Loft", "Hanio", "002", "12,5"),
    (3, "West Lake Studio", "Hanoi", "003", "10"),
    (4, "Train Street Room", "Hanoi", "002", "12.5"),
    (5, "Rose Villa, Garden View", "Da Nang", "490", "8,5"),
    (6, "Beach Corner", "Da Nang", "491", "8.5"),
    (7, "Saigon Attic", "Saigon", "760", "7"),
    (8, "Pasteur Flat", "Saigon", "761", "n/a"),
    (9, "Pine Hill Cabin", "Da Lat", "672", "9"),
    (10, "Lantern Home", "Hoi An", "503", "11,0"),
    (11, "Rice Field Stay", "Sa Pa", "088", "10"),
    (12, "Harbor Room", "Hai Phong", "303", ""),
]
NIGHTLY = [450_000, 620_000, 380_000, 510_000, 900_000, 750_000, 560_000, 640_000, 420_000, 580_000, 330_000, 470_000]
COUNTRIES = [("VN", "vi"), ("VN", "vi"), ("KR", "ko"), ("FR", "fr"), ("US", "en")]
EXTRAS = [("breakfast", 80_000), ("airport_pickup", 250_000), ("motorbike", 150_000)]


def iso(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def make_booking(rnd: random.Random, booking_id: int, created: datetime) -> dict:
    def pick(seq):
        return seq[int(rnd.random() * len(seq))]

    listing_id = 1 + int(rnd.random() * 12)
    nights = 1 + int(rnd.random() * 5)
    country, language = pick(COUNTRIES)
    extras = [{"code": c, "price": p} for c, p in EXTRAS if rnd.random() < 0.25]
    return {
        "id": booking_id,
        "user_id": 1 + int(rnd.random() * 60),
        "listing_id": listing_id,
        "status": pick(["paid", "paid", "paid", "pending"]),
        "nights": nights,
        "amount": nights * NIGHTLY[listing_id - 1] + sum(e["price"] for e in extras),
        "contact": {"country": country, "language": language},
        "extras": extras,
        "created_at": iso(created),
        "updated_at": iso(created),
    }


def change(rows: dict, booking_id: int, when: str, status: str) -> None:
    rows[booking_id] = {**rows[booking_id], "status": status, "updated_at": when}


def build_days() -> dict[int, list[dict]]:
    """What the API holds at the end of each day. A day is a full snapshot of the source."""
    rnd = random.Random(44)
    rows: dict[int, dict] = {}

    # Day 1: 500 bookings. Row 44 is the booking from the comic: user 5 books listing 2 on
    # 4 January 2020. Before it a booking arrives every 3 hours, after it every 20 minutes.
    row_44 = at("2020-01-04T09:30:00Z")
    for i in range(1, 501):
        rows[i] = make_booking(rnd, i, row_44 + (i - 44) * timedelta(minutes=180 if i < 44 else 20))
    rows[44].update(user_id=5, listing_id=2, status="paid", nights=2, amount=1_240_000,
                    contact={"country": "VN", "language": "vi"}, extras=[])
    for i in range(10, 500, 10):  # 49 older bookings were changed later
        created = at(rows[i]["created_at"])
        change(rows, i, iso(created + timedelta(hours=3, minutes=7)), "cancelled" if i % 30 == 0 else "paid")
    # Three rows share the newest updated_at of day 1: a tie exactly on the watermark.
    for i in (498, 499, 500):
        change(rows, i, "2020-01-10T23:59:30Z", "paid")
    day1 = sorted(rows.values(), key=lambda r: r["id"])

    # Day 2: 40 new bookings and 25 changed ones. Booking 501 was saved in the same second
    # as the day 1 watermark, after the day 1 extract had run.
    rows = {r["id"]: r for r in day1}
    rows[501] = make_booking(rnd, 501, at("2020-01-10T23:59:30Z"))
    for i in range(502, 541):
        rows[i] = make_booking(rnd, i, at("2020-01-11T00:10:00Z") + timedelta(minutes=35 * (i - 502)))
    for n, i in enumerate(range(401, 451, 2)):
        change(rows, i, iso(at("2020-01-11T01:00:00Z") + timedelta(minutes=50 * n)), "cancelled" if n % 5 == 0 else "paid")
    day2 = sorted(rows.values(), key=lambda r: r["id"])

    # Day 3: 30 new, 15 changed, 2 late, 3 deleted.
    rows = {r["id"]: r for r in day2}
    for i in range(541, 571):
        rows[i] = make_booking(rnd, i, at("2020-01-12T00:15:00Z") + timedelta(minutes=45 * (i - 541)))
    for n, i in enumerate(range(502, 532, 2)):
        change(rows, i, iso(at("2020-01-12T02:00:00Z") + timedelta(minutes=80 * n)), "cancelled" if n % 4 == 0 else "paid")
    # Late rows: changed on day 2 before the day 2 watermark, but visible only on day 3.
    change(rows, 121, "2020-01-11T20:15:00Z", "cancelled")
    change(rows, 122, "2020-01-11T20:40:00Z", "cancelled")
    for i in (77, 305, 460):  # hard deletes: the rows are simply gone
        del rows[i]
    day3 = sorted(rows.values(), key=lambda r: r["id"])

    # Day 4: 20 new bookings from a new app version. The shape changed.
    rows = {r["id"]: r for r in day3}
    for i in range(571, 591):
        b = make_booking(rnd, i, at("2020-01-13T00:20:00Z") + timedelta(minutes=60 * (i - 571)))
        b["night_count"] = b.pop("nights")            # renamed
        b["channel"] = "app" if i % 2 else "web"      # added
        if i % 5 == 0:
            b["amount"] = str(b["amount"])            # number became text: 575, 580, 585, 590
        if i in (577, 588):
            b["amount"] = "n/a"                       # text that is not a number
        if i == 583:
            b["listing_id"] = None                    # a required field is empty
        rows[i] = b
    day4 = sorted(rows.values(), key=lambda r: r["id"])
    return {1: day1, 2: day2, 3: day3, 4: day4}


def build_payments(bookings: list[dict], day: str, rnd: random.Random, first_id: int) -> list[dict]:
    """One payment per paid booking changed on `day`. A nested object and a list, as payment tools send."""
    out = []
    for b in bookings:
        if b["status"] != "paid" or not b["updated_at"].startswith(day):
            continue
        card = rnd.random() < 0.6
        out.append({
            "payment_id": f"pay_{first_id + len(out):04d}",
            "booking_id": b["id"],
            "amount": b["amount"],
            "method": {"type": "card", "last4": f"{int(rnd.random() * 10000):04d}"} if card else {"type": "cash"},
            "paid_at": b["updated_at"],
        })
    return out


def main() -> None:
    days = build_days()
    (DATA / "api").mkdir(parents=True, exist_ok=True)
    for day, rows in days.items():
        lines = ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
        (DATA / "api" / f"day{day}.json").write_text(f"[\n{lines}\n]\n", encoding="utf-8")

    files = DATA / "files"
    files.mkdir(exist_ok=True)
    with open(files / "listings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(["listing_id", "name", "city", "district_code", "commission_pct"])
        w.writerows(LISTINGS)

    rnd = random.Random(7)
    next_id = 1
    for source_day, date in ((1, "2020-01-10"), (2, "2020-01-11"), (3, "2020-01-12")):
        rows = build_payments(days[source_day], date, rnd, next_id)
        next_id += len(rows)
        text = "".join(json.dumps(r) + "\n" for r in rows)
        (files / f"payments_{date}.jsonl").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
    print(f"Wrote fixtures to {DATA}")
```

`source/api.py`

```python file=source/api.py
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
```

`source/client.py`

```python file=source/client.py
"""A finished client for the booking API: the pieces you build in stages 2 and 3, put together.

From stage 4 on, exercises import it, so they work even if you skipped an earlier one.
"""

import os
import time

import requests

RETRY_STATUS = {429, 500, 502, 503, 504}


def get_json(url: str, params: dict | None = None, max_attempts: int = 5, sleep=time.sleep) -> dict:
    """GET with the API key, a timeout and retries. Raises when it gives up."""
    headers = {"Authorization": f"Bearer {os.environ.get('BOOKINGS_API_KEY', 'learn-key')}"}
    for attempt in range(1, max_attempts + 1):
        retry_after = None
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)
        except (requests.ConnectionError, requests.Timeout):
            if attempt == max_attempts:
                raise
        else:
            if response.status_code not in RETRY_STATUS or attempt == max_attempts:
                break
            retry_after = response.headers.get("Retry-After")
        sleep(float(retry_after) if retry_after else min(2.0 ** (attempt - 1), 30.0))
    response.raise_for_status()
    return response.json()


def fetch_bookings(base_url: str, since: str | None = None, until: str | None = None, sleep=time.sleep) -> list[dict]:
    """Every booking with since <= updated_at < until, oldest change first. None means no limit."""
    params = {"limit": 100}
    if since:
        params["updated_since"] = since
    if until:
        params["updated_until"] = until
    rows = []
    while True:
        body = get_json(f"{base_url}/v2/bookings", params, sleep=sleep)
        rows += body["data"]
        if not body["next_cursor"]:
            return rows
        params["cursor"] = body["next_cursor"]


def fetch_ids(base_url: str, sleep=time.sleep) -> list[int]:
    """The id of every booking that exists in the source now."""
    return get_json(f"{base_url}/v2/bookings/ids", sleep=sleep)["ids"]
```

`source/warehouse.py`

```python file=source/warehouse.py
"""The local warehouse: one DuckDB file, work/warehouse.duckdb.

    python -m source.warehouse "SELECT count(*) FROM raw_bookings"
    python -m source.warehouse "SHOW TABLES"
    python -m source.warehouse --db work/dlt_first.duckdb "SHOW ALL TABLES"
"""

import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
WAREHOUSE = ROOT / "work" / "warehouse.duckdb"
COLUMNS = ["id", "user_id", "listing_id", "status", "nights", "amount", "created_at", "updated_at"]


def connect(path: Path | str = WAREHOUSE) -> duckdb.DuckDBPyConnection:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(path))


def create_bookings_table(conn, table: str) -> None:
    """Create `table` for bookings if it does not exist. Timestamps are UTC."""
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS {table} (
            id BIGINT, user_id BIGINT, listing_id BIGINT, status VARCHAR,
            nights BIGINT, amount BIGINT, created_at TIMESTAMP, updated_at TIMESTAMP
        )""")


def insert_bookings(conn, table: str, rows) -> None:
    """Append API rows to `table`. Fields the table does not have are ignored."""
    values = [[row.get(c) for c in COLUMNS] for row in rows]
    if values:
        marks = ", ".join("?" for _ in COLUMNS)
        conn.executemany(f"INSERT INTO {table} ({', '.join(COLUMNS)}) VALUES ({marks})", values)


def upsert_bookings(conn, table: str, rows) -> None:
    """Insert new ids and update known ids, unless the stored row is newer. Safe to repeat."""
    create_bookings_table(conn, table)
    conn.execute("DROP TABLE IF EXISTS _batch")
    create_bookings_table(conn, "_batch")
    insert_bookings(conn, "_batch", rows)
    sets = ", ".join(f"{c} = s.{c}" for c in COLUMNS)
    values = ", ".join(f"s.{c}" for c in COLUMNS)
    conn.execute(f"""
        MERGE INTO {table} AS t
        USING (SELECT * FROM _batch QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC) = 1) AS s
        ON t.id = s.id
        WHEN MATCHED AND s.updated_at >= t.updated_at THEN UPDATE SET {sets}
        WHEN NOT MATCHED THEN INSERT ({', '.join(COLUMNS)}) VALUES ({values})""")
    conn.execute("DROP TABLE _batch")


def read_state(conn, stream: str) -> str | None:
    """The saved watermark of `stream`, or None before the first load."""
    conn.execute("CREATE TABLE IF NOT EXISTS _ingest_state (stream VARCHAR PRIMARY KEY, cursor_value VARCHAR NOT NULL)")
    row = conn.execute("SELECT cursor_value FROM _ingest_state WHERE stream = ?", [stream]).fetchone()
    return row[0] if row else None


def write_state(conn, stream: str, cursor_value: str) -> None:
    """Save the watermark of `stream`, replacing the old one."""
    conn.execute("CREATE TABLE IF NOT EXISTS _ingest_state (stream VARCHAR PRIMARY KEY, cursor_value VARCHAR NOT NULL)")
    conn.execute("INSERT OR REPLACE INTO _ingest_state VALUES (?, ?)", [stream, cursor_value])


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m source.warehouse")
    parser.add_argument("sql")
    parser.add_argument("--db", default=str(WAREHOUSE))
    args = parser.parse_args()
    found = Path(args.db).exists()
    if not found:
        print(f"{args.db} does not exist yet, so this runs on an empty database.")
    try:
        with duckdb.connect(args.db, read_only=True) if found else duckdb.connect() as conn:
            conn.sql(args.sql).show(max_width=160)
    except duckdb.Error as e:
        raise SystemExit(str(e))


if __name__ == "__main__":
    main()
```

`.dlt/config.toml`

```toml file=.dlt/config.toml
[runtime]
dlthub_telemetry = false
log_level = "ERROR"
```

`checks/conftest.py`

```python file=checks/conftest.py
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
```

## 7. How to read the items

Items are in curriculum order. **Goal** is what the learner can do afterwards. For a lesson, the outline lists its sections in order. For an exercise:

- **Scaffold**: the file as the learner gets it. Its docstring is the task statement, word for word.
- **Pass**: what the check decides on, then why the untouched scaffold fails and which wrong answers it catches.
- **Hints**: the content of `hints/stageN/<id>.md`, one `## Hint N` section each. Put the code of hint 3 in a code block.
- **Solution** and **Check**: complete files, tested against each other.

## Stage 0 — Setup and first contact

**Quiz topics** (`quiz/stage0.yaml`, one question or more each):

1. Extract and load as two steps
2. ETL and ELT
3. Why the raw copy is kept
4. What the warehouse is for compared to the app database
5. Reading a JSON answer (`data`, `total_pages`)
6. What 401 means
7. Why `CREATE TABLE IF NOT EXISTS` matters on a second run
8. Which day of the source you are looking at

### `what_is_ingestion` (lesson): What data ingestion is

**Goal.** The learner can say what extract and load mean and where ingestion sits before modeling and dashboards.

**Outline.** (1) An's problem: Linh asks how many bookings there were yesterday, the rows are in Tuan's app database, and heavy questions there slow the app. (2) Extract: get a copy of the data out of the source. (3) Load: put it in the warehouse. (4) ETL and ELT: transform before or after the load. This course loads first and keeps a raw copy, so a mistake in the transformation can be redone without asking the source again. (5) What makes it hard: many pages, failures, only changes, running twice, a shape that changes. One line each, with the stage that covers it. (6) DuckDB from Python, the tools for `first_load`: `conn.execute(sql)`, `conn.executemany(sql, list_of_rows)` with one `?` per value, `.fetchone()` and `.fetchall()`. (7) Setup: `ingestion-learn doctor`.

**Diagram.** Left to right: the app database behind the booking API, a CSV sheet and payment files. Arrows "extract" and "load" into one warehouse with `raw_` tables, then `stg_` tables, then a chart. Highlight the two arrows.

**Worked example.** Row 44 (user 5, listing 2, 2020-01-04, paid, 1240000) as JSON from the API, then as a row in `raw_bookings`.

### `the_booking_source` (lesson): The booking API and its four days

**Goal.** The learner can start the source, ask it a question with curl, and knows the source changes from day to day.

**Outline.** (1) Three terminals: the course, the API, and your commands. (2) `python -m source.api` and `curl -s http://127.0.0.1:8765/health`. (3) The four paths, as a table. (4) Days: `--day 2` is the same source one day later. Table of days 1 to 4 with 500, 540, 567 and 587 bookings. Do not reveal the late and deleted rows yet: say "some rows change". (5) The files in `data/files`. (6) Your warehouse: `work/warehouse.duckdb`, and `python -m source.warehouse "SHOW TABLES"`. Before your first load the file does not exist, and the command says so and uses an empty database. DuckDB allows one writing program at a time: a second one fails with `Could not set lock on file`. (7) The checks start their own API and warehouse, so nothing you do can break them.

**Diagram.** Three terminal windows side by side (course, API, commands), with an arrow from the command window to the API and one to the `work/warehouse.duckdb` file.

**Worked example.** The real answer of `/health`: `{"status": "ok", "day": 1, "bookings": 500}`. The error when the port is taken: `Could not use port 8765: ... Stop the other program or pass --port 8766.`

### `first_request` (exercise): Ask the API your first questions

Lesson page: `the_booking_source`.

**Goal.** Read status, fields and a status code from real HTTP answers.

**Scaffold.**

```python file=originals/stage0/first_request.py
"""Exercise: talk to the booking API.

In a second terminal, start the API and leave it running:

    python -m source.api

In a third terminal, run each curl command and replace None with what you see.
Text goes in quotes. Numbers do not.
"""

# curl -s http://127.0.0.1:8765/health
# The value of "status":
API_STATUS = None

# The same answer. How many bookings are there?
BOOKING_COUNT = None

# curl -s "http://127.0.0.1:8765/bookings?page=1&per_page=50"
# Scroll to the end of the answer. The value of "total_pages":
TOTAL_PAGES = None

# curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8765/v2/bookings
# This path needs a key and you sent none. Which status code comes back?
STATUS_WITHOUT_KEY = None
```

**Solution outline.** Run the three curl commands and copy four values.

```python file=solutions/stage0/first_request.py
API_STATUS = "ok"
BOOKING_COUNT = 500
TOTAL_PAGES = 10
STATUS_WITHOUT_KEY = 401
```

**Pass.** Each constant equals what the day 1 API sends: `ok`, 500, 10 and the number 401. **Scaffold fails** because all four are `None`. Text in place of a number (`"500"`) also fails.

**Check.**

```python file=checks/stage0/test_first_request.py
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
```

**Hints.**

1. Start the API in its own terminal with `python -m source.api`. It must keep running while you use curl in another one.
2. `/health` answers with `status` and `bookings`. The page answer ends with `total` and `total_pages`. The last command prints only the status code.
3. The status is the text `"ok"`. With 500 bookings and 50 per page there are 500 / 50 pages. A path that needs a key answers 401 when you send none.

### `first_load` (exercise): Load three bookings into DuckDB

Lesson page: `what_is_ingestion`.

**Goal.** Create a table and insert rows from Python dicts.

**Scaffold.**

```python file=originals/stage0/first_load.py
"""Exercise: load three bookings into DuckDB.

`rows` is a list of dicts from the API, such as
    {"id": 44, "user_id": 5, "listing_id": 2, "created_at": "2020-01-04T09:30:00Z", ...}

TASK: write load_bookings(conn, rows).
- Create the table raw_bookings if it does not exist, with the columns
  id INTEGER, user_id INTEGER, listing_id INTEGER, created_at TIMESTAMP.
- Insert one row per booking. Ignore the other fields.
- Return how many rows raw_bookings has now.
"""


def load_bookings(conn, rows: list[dict]) -> int:
    # TODO: create the table, insert the rows, return the count
    raise NotImplementedError


if __name__ == "__main__":  # python -m exercises.stage0.first_load
    from source.api import load_day
    from source.warehouse import connect

    print(load_bookings(connect(), load_day(1)[42:45]), "rows in raw_bookings")
```

**Solution outline.** `CREATE TABLE IF NOT EXISTS`, `executemany` with placeholders, `SELECT count(*)`.

```python file=solutions/stage0/first_load.py
def load_bookings(conn, rows: list[dict]) -> int:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw_bookings (
            id INTEGER, user_id INTEGER, listing_id INTEGER, created_at TIMESTAMP
        )""")
    conn.executemany(
        "INSERT INTO raw_bookings VALUES (?, ?, ?, ?)",
        [[r["id"], r["user_id"], r["listing_id"], r["created_at"]] for r in rows],
    )
    return conn.execute("SELECT count(*) FROM raw_bookings").fetchone()[0]
```

**Pass.** Loading bookings 43 to 45 returns 3; row 44 is `(44, 5, 2, 2020-01-04 09:30)` with a real TIMESTAMP; a second call adds to the table and does not fail. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage0/test_first_load.py
from datetime import datetime

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage0.first_load")
ROWS = load_day(1)[42:45]


def test_returns_the_number_of_rows(conn):
    assert call(module.load_bookings, conn, ROWS) == 3, "Return the number of rows in raw_bookings: 3 here."


def test_table_holds_the_rows(conn):
    call(module.load_bookings, conn, ROWS)
    rows = conn.execute("SELECT id, user_id, listing_id, created_at FROM raw_bookings ORDER BY id").fetchall()
    assert len(rows) == 3, "raw_bookings should hold the 3 rows you were given."
    assert rows[1] == (44, 5, 2, datetime(2020, 1, 4, 9, 30)), "Row 44 should be user 5, listing 2, 2020-01-04 09:30 as a TIMESTAMP."


def test_second_load_does_not_fail(conn):
    call(module.load_bookings, conn, ROWS[:1])
    assert call(module.load_bookings, conn, ROWS[1:]) == 3, "A second load should add to the table. Use CREATE TABLE IF NOT EXISTS."
```

**Hints.**

1. Three steps: create the table, insert the rows, count them. `conn.execute(sql)` runs one statement.
2. `conn.executemany("INSERT INTO raw_bookings VALUES (?, ?, ?, ?)", values)` inserts a list of lists. Build that list from the dicts, in the order of the columns. DuckDB turns the text `2020-01-04T09:30:00Z` into a TIMESTAMP by itself.
3. Values: `[[r["id"], r["user_id"], r["listing_id"], r["created_at"]] for r in rows]`. Count: `conn.execute("SELECT count(*) FROM raw_bookings").fetchone()[0]`. Create with `CREATE TABLE IF NOT EXISTS raw_bookings (id INTEGER, user_id INTEGER, listing_id INTEGER, created_at TIMESTAMP)`.

## Stage 1 — Load files

**Quiz topics** (`quiz/stage1.yaml`, one question or more each):

1. Why raw columns are text
2. `TRY_CAST` compared to `CAST`
3. Codes that look like numbers
4. Decimal commas
5. JSON array compared to JSON Lines
6. Reaching a nested field
7. Time zones when casting
8. Why to store the source file and load time

### `files_as_text` (lesson): CSV files are only text

**Goal.** The learner loads a CSV without losing information and gives it types in a second step.

**Outline.** (1) A CSV has no types: `head -5 data/files/listings.csv`. (2) What goes wrong when a tool guesses: `002` becomes 2 in Excel or pandas, and whether `12,5` is a number depends on the region set on the computer. DuckDB guesses more carefully (it keeps `002` as text here) but still guesses, from a sample of rows. (3) `read_csv` with `delim`, `header` and `all_varchar`. (4) Two steps: `raw_listings` is the file as it is, `stg_listings` has the types. (5) `CAST` stops at the first bad value, `TRY_CAST` gives NULL. (6) Count the NULLs after a `TRY_CAST`, or bad data stays hidden.

**Diagram.** The sheet with `Hanio`, `002` and `12,5`; an arrow to `raw_listings` with the same text; an arrow to `stg_listings` with `002` and 12.50. Highlight `12,5`.

**Worked example.** `SELECT CAST('12,5' AS DECIMAL(5,2))` fails with `Conversion Error: Could not convert string "12,5" to DECIMAL(5,2)`. `TRY_CAST` of the same value returns NULL. `replace('12,5', ',', '.')` first gives 12.50.

### `load_csv_raw` (exercise): Load a CSV as it is

Lesson page: `files_as_text`.

**Goal.** Load a file without changing any value.

**Scaffold.**

```python file=originals/stage1/load_csv_raw.py
"""Exercise: load a CSV file as it is.

data/files/listings.csv is a sheet that people type by hand. Look at it first:

    head -5 data/files/listings.csv

TASK: write SQL that creates the table raw_listings from the file.
- Create the table with CREATE OR REPLACE TABLE raw_listings AS SELECT ...
- Read the file with read_csv. The separator is a semicolon and the first line is the header.
- Load every column as text. Fix nothing: Hanio and 12,5 stay as they are.
"""

LOAD_LISTINGS = """
-- your SQL here
"""
```

**Solution outline.** `CREATE OR REPLACE TABLE ... AS SELECT * FROM read_csv(...)` with three options.

```python file=solutions/stage1/load_csv_raw.py
LOAD_LISTINGS = """
CREATE OR REPLACE TABLE raw_listings AS
SELECT *
FROM read_csv('data/files/listings.csv', delim = ';', header = true, all_varchar = true);
"""
```

**Pass.** `raw_listings` has 12 rows and the five column names; every column is VARCHAR; listing 2 is still `Hanio`, `002`, `12,5`. **Scaffold fails:** the SQL is empty. Without `all_varchar`, `listing_id` becomes BIGINT and the check says so.

**Check.**

```python file=checks/stage1/test_load_csv_raw.py
from checks.conftest import load_exercise, run_sql

module = load_exercise("stage1.load_csv_raw")


def prepare(conn):
    run_sql(conn, module, "LOAD_LISTINGS")
    return conn


def test_all_rows_and_columns(conn):
    table = prepare(conn)
    assert table.execute("SELECT count(*) FROM raw_listings").fetchone()[0] == 12, "raw_listings should have 12 rows."
    names = [r[0] for r in table.execute("DESCRIBE raw_listings").fetchall()]
    assert names == ["listing_id", "name", "city", "district_code", "commission_pct"], f"Columns are {names}. Check delim and header."


def test_every_column_is_text(conn):
    table = prepare(conn)
    typed = [r[0] for r in table.execute("DESCRIBE raw_listings").fetchall() if r[1] != "VARCHAR"]
    assert not typed, f"These columns are not VARCHAR: {typed}. Load the file with all_varchar = true."


def test_values_are_untouched(conn):
    table = prepare(conn)
    row = table.execute("SELECT city, district_code, commission_pct FROM raw_listings WHERE name = 'Old Quarter Loft'").fetchone()
    assert row == ("Hanio", "002", "12,5"), f"Listing 2 is {row}. Raw data must match the file, mistakes included."
```

**Hints.**

1. `SELECT * FROM read_csv('path')` reads a file like a table. Options go inside the brackets after the path.
2. You need three options: `delim` for the separator, `header` for the first line, and `all_varchar` to keep every column as text.
3. `read_csv('data/files/listings.csv', delim = ';', header = true, all_varchar = true)`, with `CREATE OR REPLACE TABLE raw_listings AS SELECT * FROM` in front.

### `type_listings` (exercise): Give the listings real types

Lesson page: `files_as_text`.

**Goal.** Cast text to types without losing rows.

**Scaffold.**

```python file=originals/stage1/type_listings.py
"""Exercise: give the listings real types.

raw_listings has five VARCHAR columns: listing_id, name, city, district_code, commission_pct.
The checker creates it for you.

TASK: write SQL that creates the table stg_listings with all 12 rows and these columns:
- listing_id      INTEGER
- name, city, district_code   VARCHAR, unchanged
- commission_pct  DECIMAL(5, 2). Some rows use a comma: 12,5 means 12.5.
  A value that is not a number (n/a) or is missing becomes NULL. Do not lose the row.
"""

TYPE_LISTINGS = """
-- your SQL here
"""
```

**Solution outline.** `CAST` for the id, `replace` then `TRY_CAST` for the commission, the rest unchanged.

```python file=solutions/stage1/type_listings.py
TYPE_LISTINGS = """
CREATE OR REPLACE TABLE stg_listings AS
SELECT
    CAST(listing_id AS INTEGER) AS listing_id,
    name,
    city,
    district_code,
    TRY_CAST(replace(commission_pct, ',', '.') AS DECIMAL(5, 2)) AS commission_pct
FROM raw_listings;
"""
```

**Pass.** Column names and types match exactly; listings 1, 2 and 5 are 12.50, 12.50 and 8.50; all 12 rows are there and only listings 8 and 12 have NULL; listing 11 keeps the code `088`. **Scaffold fails:** the SQL is empty. Catches a missing `replace` (extra NULLs) and a `WHERE` that drops bad rows.

**Check.**

```python file=checks/stage1/test_type_listings.py
from decimal import Decimal

from checks.conftest import load_exercise, run_sql

module = load_exercise("stage1.type_listings")


def prepare(conn):
    conn.execute("""CREATE TABLE raw_listings AS SELECT * FROM read_csv('data/files/listings.csv',
                    delim = ';', header = true, all_varchar = true)""")
    run_sql(conn, module, "TYPE_LISTINGS")
    return conn


def test_types(conn):
    table = prepare(conn)
    types = {r[0]: r[1] for r in table.execute("DESCRIBE stg_listings").fetchall()}
    want = {"listing_id": "INTEGER", "name": "VARCHAR", "city": "VARCHAR", "district_code": "VARCHAR",
            "commission_pct": "DECIMAL(5,2)"}
    assert types == want, f"Expected INTEGER, three times VARCHAR and DECIMAL(5,2). Your columns are {types}."


def test_decimal_commas(conn):
    table = prepare(conn)
    rows = dict(table.execute("SELECT listing_id, commission_pct FROM stg_listings").fetchall())
    assert (rows[2], rows[5], rows[1]) == (Decimal("12.50"), Decimal("8.50"), Decimal("12.50")), "Turn 12,5 into 12.5 before you cast."


def test_bad_values_become_null(conn):
    table = prepare(conn)
    rows = dict(table.execute("SELECT listing_id, commission_pct FROM stg_listings").fetchall())
    assert len(rows) == 12, f"stg_listings has {len(rows)} listings, expected 12. Keep the rows with a bad commission."
    assert sorted(i for i, v in rows.items() if v is None) == [8, 12], "Only listings 8 (n/a) and 12 (empty) should have a NULL commission."


def test_leading_zeros_stay(conn):
    table = prepare(conn)
    code = table.execute("SELECT district_code FROM stg_listings WHERE listing_id = 11").fetchone()[0]
    assert code == "088", f"District code is {code!r}, expected '088'. It is a code, not a number."
```

**Hints.**

1. Write one line per column in the SELECT. Only two columns need work: `listing_id` and `commission_pct`.
2. First turn the comma into a point with `replace(commission_pct, ',', '.')`. Then cast. `CAST` would stop at `n/a`.
3. `TRY_CAST(replace(commission_pct, ',', '.') AS DECIMAL(5, 2)) AS commission_pct`, and `CAST(listing_id AS INTEGER) AS listing_id`.

### `json_files` (lesson): JSON, JSON Lines and folders of files

**Goal.** The learner can load nested JSON and a folder of daily files.

**Outline.** (1) A JSON array and JSON Lines: one object per line, so a file can grow and be read line by line. (2) `read_json(..., format = 'newline_delimited')`. (3) A nested object becomes a STRUCT: `method.type`. A key missing in some lines gives NULL. (4) Time: DuckDB reads `paid_at` as TIMESTAMP WITH TIME ZONE. A plain cast to TIMESTAMP gives the local time of your computer; `AT TIME ZONE 'UTC'` gives UTC. (5) Many files: `*` in the path, `filename = true`. (6) Two columns to add to every load: source file and load time.

**Diagram.** Three files `payments_2020-01-10/11/12.jsonl` (39, 44 and 36 rows) flowing into one table with the columns `payment_id`, `source_file`, `loaded_at`. Highlight `source_file`.

**Worked example.** `DESCRIBE SELECT * FROM read_json('data/files/payments_2020-01-10.jsonl')` shows `method` as `STRUCT("type" VARCHAR, last4 VARCHAR)`. The payment at `2020-01-10T23:59:30Z` with a plain cast on a computer in Hanoi: `2020-01-11 06:59:30`, the wrong day.

### `load_jsonl` (exercise): Load JSON Lines with a nested field

Lesson page: `json_files`.

**Goal.** Flatten a nested object and keep the time in UTC.

**Scaffold.**

```python file=originals/stage1/load_jsonl.py
"""Exercise: load a JSON Lines file with a nested field.

data/files/payments_2020-01-10.jsonl has one payment per line. Look at two lines:

    head -2 data/files/payments_2020-01-10.jsonl

TASK: write SQL that creates the table raw_payments with these columns, in this order:
- payment_id, booking_id, amount   as they are in the file
- method_type    the "type" inside "method"
- card_last4     the "last4" inside "method" (cash payments have none: NULL)
- paid_at        as a TIMESTAMP in UTC. DuckDB reads it as TIMESTAMP WITH TIME ZONE,
                 so convert it with AT TIME ZONE 'UTC'
"""

LOAD_PAYMENTS = """
-- your SQL here
"""
```

**Solution outline.** `read_json`, dot access into the struct, `AT TIME ZONE 'UTC'`.

```python file=solutions/stage1/load_jsonl.py
LOAD_PAYMENTS = """
CREATE OR REPLACE TABLE raw_payments AS
SELECT
    payment_id,
    booking_id,
    amount,
    method.type AS method_type,
    method.last4 AS card_last4,
    paid_at AT TIME ZONE 'UTC' AS paid_at
FROM read_json('data/files/payments_2020-01-10.jsonl', format = 'newline_delimited');
"""
```

**Pass.** Six columns in order; 39 rows; every card payment has a 4 character `card_last4` and every cash payment NULL; `paid_at` is a TIMESTAMP and the last one is `2020-01-10 23:59:30`. **Scaffold fails:** the SQL is empty. Catches `CAST(paid_at AS TIMESTAMP)`, because the check runs with the time zone of Hanoi.

**Check.**

```python file=checks/stage1/test_load_jsonl.py
from datetime import datetime

from checks.conftest import load_exercise, run_sql

module = load_exercise("stage1.load_jsonl")


def prepare(conn):
    run_sql(conn, module, "LOAD_PAYMENTS")
    return conn


def test_columns(conn):
    table = prepare(conn)
    names = [r[0] for r in table.execute("DESCRIBE raw_payments").fetchall()]
    assert names == ["payment_id", "booking_id", "amount", "method_type", "card_last4", "paid_at"], f"Columns are {names}."


def test_rows(conn):
    table = prepare(conn)
    assert table.execute("SELECT count(*) FROM raw_payments").fetchone()[0] == 39, "raw_payments should have 39 rows, one per line."


def test_nested_fields(conn):
    table = prepare(conn)
    cards, cash = table.execute("""SELECT count(*) FILTER (WHERE method_type = 'card' AND length(card_last4) = 4),
        count(*) FILTER (WHERE method_type = 'cash' AND card_last4 IS NULL) FROM raw_payments""").fetchone()
    assert cards + cash == 39 and cards and cash, "Cards need a 4 character card_last4. Cash payments have none, so NULL."


def test_paid_at_is_a_timestamp(conn):
    table = prepare(conn)
    kind = {r[0]: r[1] for r in table.execute("DESCRIBE raw_payments").fetchall()}["paid_at"]
    assert kind == "TIMESTAMP", f"paid_at is {kind}, expected TIMESTAMP."
    value = table.execute("SELECT max(paid_at) FROM raw_payments").fetchone()[0]
    assert value == datetime(2020, 1, 10, 23, 59, 30), f"The last payment is at {value}, expected 23:59:30 UTC. Use AT TIME ZONE 'UTC', not a cast."
```

**Hints.**

1. `read_json` works like `read_csv`. Look at it first: `python -m source.warehouse "SELECT * FROM read_json('data/files/payments_2020-01-10.jsonl') LIMIT 3"`. Then name the columns you need.
2. `method` is one column with fields inside. Reach them with a dot: `method.type`. Rename with `AS method_type`.
3. `method.last4 AS card_last4` and `paid_at AT TIME ZONE 'UTC' AS paid_at`, from `read_json('data/files/payments_2020-01-10.jsonl', format = 'newline_delimited')`.

### `load_many_files` (exercise): Load a folder of daily files

Lesson page: `json_files`.

**Goal.** Load many files at once and record where each row came from.

**Scaffold.**

```python file=originals/stage1/load_many_files.py
"""Exercise: load a folder of daily files, and remember where each row came from.

The payment tool drops one file per day in data/files: payments_2020-01-10.jsonl,
payments_2020-01-11.jsonl and payments_2020-01-12.jsonl.

TASK: write SQL that creates the table raw_payments from all of them with one read_json.
- payment_id, booking_id, amount   as they are in the files
- source_file    the file each row came from
- loaded_at      the time of the load
"""

LOAD_ALL_PAYMENTS = """
-- your SQL here
"""
```

**Solution outline.** A `*` in the path, `filename = true`, `now()`.

```python file=solutions/stage1/load_many_files.py
LOAD_ALL_PAYMENTS = """
CREATE OR REPLACE TABLE raw_payments AS
SELECT
    payment_id,
    booking_id,
    amount,
    filename AS source_file,
    now() AS loaded_at
FROM read_json('data/files/payments_*.jsonl', format = 'newline_delimited', filename = true);
"""
```

**Pass.** 119 rows with 119 different ids; `source_file` ends in the three dates; `loaded_at` is a timestamp from the last day. The five column names match. **Scaffold fails:** the SQL is empty.

**Check.**

```python file=checks/stage1/test_load_many_files.py
from checks.conftest import load_exercise, run_sql

module = load_exercise("stage1.load_many_files")


def prepare(conn):
    run_sql(conn, module, "LOAD_ALL_PAYMENTS")
    return conn


def test_all_files_are_loaded(conn):
    table = prepare(conn)
    n = table.execute("SELECT count(*), count(DISTINCT payment_id) FROM raw_payments").fetchone()
    assert n == (119, 119), f"raw_payments has {n[0]} rows, expected 119 from the three files. Use a * in the path."


def test_columns(conn):
    table = prepare(conn)
    names = [r[0] for r in table.execute("DESCRIBE raw_payments").fetchall()]
    assert names == ["payment_id", "booking_id", "amount", "source_file", "loaded_at"], f"Columns are {names}. Use the five names of the task."


def test_source_file(conn):
    table = prepare(conn)
    files = [r[0] for r in table.execute("SELECT DISTINCT source_file FROM raw_payments ORDER BY 1").fetchall()]
    days = [str(f)[-16:] for f in files]
    assert days == ["2020-01-10.jsonl", "2020-01-11.jsonl", "2020-01-12.jsonl"], f"source_file holds {files}. Fill it from the filename column."


def test_loaded_at(conn):
    table = prepare(conn)
    kind = {r[0]: r[1] for r in table.execute("DESCRIBE raw_payments").fetchall()}.get("loaded_at", "missing")
    assert kind.startswith("TIMESTAMP"), f"loaded_at is {kind}. Fill it with now()."
    fresh = table.execute("SELECT bool_and(loaded_at > now() - INTERVAL 1 DAY) FROM raw_payments").fetchone()[0]
    assert fresh, "loaded_at should be the time of the load: now()."
```

**Hints.**

1. One `read_json` can read many files when the path has a `*` in it.
2. With `filename = true` you get one more column, `filename`. Rename it.
3. `SELECT payment_id, booking_id, amount, filename AS source_file, now() AS loaded_at FROM read_json('data/files/payments_*.jsonl', format = 'newline_delimited', filename = true)`.

## Stage 2 — Extract from an API

**Quiz topics** (`quiz/stage2.yaml`, one question or more each):

1. Query parameters
2. Why a timeout
3. What `raise_for_status` does
4. Where an API key belongs
5. When to stop a page loop
6. Why page numbers can repeat or skip rows
7. What a cursor is
8. Why to write to a temporary file

### `http_requests` (lesson): Requests, answers and status codes

**Goal.** The learner can send a GET request from Python and handle a bad answer.

**Outline.** (1) A request: method, address, parameters, headers. (2) An answer: status code, headers, body. Codes 200, 400, 401, 404, 429, 500, 503 with one line each. (3) `requests.get(url, params=..., timeout=10)`. requests has no timeout of its own and can wait forever. (4) `raise_for_status()`: requests does not raise on 500 by itself, so a broken answer can look like an empty one. (5) `response.json()["data"]`. (6) Keys: send them in the `Authorization` header, keep them in an environment variable, never in code or git. `export BOOKINGS_API_KEY=learn-key`.

**Diagram.** An (Python) and the API with two arrows. Request: `GET /v2/bookings`, header `Authorization`. Answer: `200`, `{"data": [...]}`. Blue circle on the status code.

**Worked example.** `curl -i http://127.0.0.1:8765/v2/bookings` shows `HTTP/1.1 401 Unauthorized` and `{"error": "missing or wrong API key"}`. The same with `-H "Authorization: Bearer learn-key"` shows 200.

### `get_one_page` (exercise): Fetch one page

Lesson page: `http_requests`.

**Goal.** Send parameters, set a timeout, and raise on errors.

**Scaffold.**

```python file=originals/stage2/get_one_page.py
"""Exercise: fetch one page of bookings with Python.

TASK: write fetch_page(base_url, page, per_page).
- GET {base_url}/bookings with the query parameters page and per_page.
- Set a timeout of 10 seconds.
- Raise an error when the API answers with 4xx or 5xx.
- Return the list of bookings: the "data" part of the JSON answer.
"""

import requests


def fetch_page(base_url: str, page: int = 1, per_page: int = 50) -> list[dict]:
    # TODO: send the request, check the status, return the rows
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    for row in fetch_page("http://127.0.0.1:8765", per_page=3):
        print(row)
```

**Solution outline.** `requests.get` with `params` and `timeout`, `raise_for_status()`, `["data"]`.

```python file=solutions/stage2/get_one_page.py
import requests


def fetch_page(base_url: str, page: int = 1, per_page: int = 50) -> list[dict]:
    response = requests.get(f"{base_url}/bookings", params={"page": page, "per_page": per_page}, timeout=10)
    response.raise_for_status()
    return response.json()["data"]
```

**Pass.** Page 2 with 20 per page is bookings 480 down to 461; the API received exactly `page` and `per_page`; every request had a timeout; a 500 raises `requests.HTTPError`. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage2/test_get_one_page.py
import requests

from checks.conftest import call, load_exercise

module = load_exercise("stage2.get_one_page")


def test_returns_the_rows_of_the_page(api):
    server = api()
    rows = call(module.fetch_page, server.url, page=2, per_page=20)
    assert isinstance(rows, list), "Return the list under \"data\", not the whole body."
    assert [r["id"] for r in rows] == list(range(480, 460, -1)), "Page 2 with per_page=20 should be bookings 480 down to 461."


def test_sends_the_parameters(api):
    server = api()
    call(module.fetch_page, server.url, page=3, per_page=10)
    assert server.requests[0]["params"] == {"page": "3", "per_page": "10"}, "Send page and per_page with params=."


def test_sets_a_timeout(api, timeouts):
    call(module.fetch_page, api().url)
    assert timeouts and None not in timeouts, "Pass timeout=10. Without it, requests can wait forever."


def test_errors_are_raised(api):
    error = None
    try:
        call(module.fetch_page, api(faults={1: (500, {})}).url)
    except Exception as e:
        error = e
    assert isinstance(error, requests.HTTPError), "The API answered 500. Call response.raise_for_status() before you read the body."
```

**Hints.**

1. Four steps: send, check, read the JSON, pick the rows out of it.
2. `requests.get(address, params={...}, timeout=10)` builds the `?page=...` part for you. `response.raise_for_status()` raises on 4xx and 5xx.
3. `response = requests.get(f"{base_url}/bookings", params={"page": page, "per_page": per_page}, timeout=10)`, then `raise_for_status()`, then `return response.json()["data"]`.

### `api_key` (exercise): Send a key without writing it down

Lesson page: `http_requests`.

**Goal.** Read a secret from the environment and fail clearly without it.

**Scaffold.**

```python file=originals/stage2/api_key.py
"""Exercise: send an API key without writing it in your code.

Paths under /v2 need the header   Authorization: Bearer <key>
The key is in the environment variable BOOKINGS_API_KEY.

TASK 1: write auth_headers().
- Return {"Authorization": "Bearer <key>"} with the key from the environment.
- If the variable is missing, raise RuntimeError with a message that names BOOKINGS_API_KEY.

TASK 2: write count_bookings(base_url).
- GET {base_url}/v2/bookings/ids with those headers. The answer is {"ids": [...]}.
- Return how many ids there are.
"""

import os

import requests


def auth_headers() -> dict:
    # TODO: read the key and build the header
    raise NotImplementedError


def count_bookings(base_url: str) -> int:
    # TODO: call the API with auth_headers() and count the ids
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    print(count_bookings("http://127.0.0.1:8765"), "bookings")
```

**Solution outline.** `os.environ.get`, `RuntimeError`, a header dict, one request.

```python file=solutions/stage2/api_key.py
import os

import requests


def auth_headers() -> dict:
    key = os.environ.get("BOOKINGS_API_KEY")
    if not key:
        raise RuntimeError("Set BOOKINGS_API_KEY before you run this.")
    return {"Authorization": f"Bearer {key}"}


def count_bookings(base_url: str) -> int:
    response = requests.get(f"{base_url}/v2/bookings/ids", headers=auth_headers(), timeout=10)
    response.raise_for_status()
    return len(response.json()["ids"])
```

**Pass.** With another key in the variable, the header holds that key; without the variable, `RuntimeError` names `BOOKINGS_API_KEY`; the count is 500; the text `learn-key` is not in the file. **Scaffold fails:** three of four tests hit `NotImplementedError`.

**Check.**

```python file=checks/stage2/test_api_key.py
from pathlib import Path

import pytest

from checks.conftest import call, load_exercise

module = load_exercise("stage2.api_key")


def test_header_uses_the_variable(monkeypatch):
    monkeypatch.setenv("BOOKINGS_API_KEY", "another-key")
    assert call(module.auth_headers) == {"Authorization": "Bearer another-key"}, "Read the key from BOOKINGS_API_KEY and send Bearer <key>."


def test_missing_key_is_explained(monkeypatch):
    monkeypatch.delenv("BOOKINGS_API_KEY")
    with pytest.raises(RuntimeError) as error:
        call(module.auth_headers)
        pytest.fail("Without BOOKINGS_API_KEY, raise a RuntimeError.")
    assert "BOOKINGS_API_KEY" in str(error.value), "Name the variable BOOKINGS_API_KEY in the error message."


def test_counts_the_bookings(api):
    server = api()
    assert call(module.count_bookings, server.url) == 500, "GET /v2/bookings/ids with your headers and count the ids."


def test_key_is_not_in_the_code():
    assert "learn-key" not in Path(module.__file__).read_text(), "Do not write the key in the file. Read it from the environment."
```

**Hints.**

1. `os.environ.get("NAME")` returns the value, or None when the variable is missing.
2. Check for a missing key first and raise. Then build the header with an f-string: the word Bearer, a space, the key.
3. `raise RuntimeError("Set BOOKINGS_API_KEY before you run this.")` and `return {"Authorization": f"Bearer {key}"}`. In task 2 pass `headers=auth_headers()` to `requests.get` and return `len(response.json()["ids"])`.

### `pagination` (lesson): Getting all the pages

**Goal.** The learner knows page numbers and cursors, and when each one loses or repeats rows.

**Outline.** (1) Why APIs send pages. (2) Page numbers: ask 1, 2, 3 until `total_pages`. (3) The weak spot: a row added at the front moves everything back by one, so the last row of page 1 comes again as the first row of page 2. A deleted row does the opposite, and one row is skipped. (4) Cursors: "give me what comes after this row". New rows cannot shift it. Send the cursor back unchanged. (5) Generators: `yield` rows, so page 2 is fetched only when page 1 is used up. (6) Stop conditions, and what an endless loop looks like. (7) Save what you fetched to a file before you load it: write to a `.tmp` file, then rename.

**Diagram.** Two rows of boxes. Top: page 1 (500 to 451), then a new booking 501 arrives and page 2 starts with 451 again (highlighted). Bottom: with a cursor (oldest change first), page 1 ends at booking 51 and page 2 starts at 52.

**Worked example.** Start `python -m source.api --busy` and run a finished `page_numbers`: `510 rows, 500 different bookings` (on a freshly started server).

### `page_numbers` (exercise): Fetch every page

Lesson page: `pagination`.

**Goal.** Loop over pages and stop at the right moment.

**Scaffold.**

```python file=originals/stage2/page_numbers.py
"""Exercise: fetch every page.

GET {base_url}/bookings?page=1&per_page=50 answers with
    {"data": [...], "page": 1, "per_page": 50, "total": 500, "total_pages": 10}

TASK: write fetch_all(base_url, per_page).
- Ask for page 1, then page 2, and so on, until you have the last page.
- Return all bookings in one list.
- Keep the timeout and raise_for_status() from the last exercises.
"""

import requests


def fetch_all(base_url: str, per_page: int = 50) -> list[dict]:
    rows = []
    # TODO: loop over the pages, add each page to rows, stop after the last one
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    rows = fetch_all("http://127.0.0.1:8765")
    print(len(rows), "rows,", len({r["id"] for r in rows}), "different bookings")
```

**Solution outline.** `while True`, collect, stop when `page >= total_pages`.

```python file=solutions/stage2/page_numbers.py
import requests


def fetch_all(base_url: str, per_page: int = 50) -> list[dict]:
    rows = []
    page = 1
    while True:
        response = requests.get(f"{base_url}/bookings", params={"page": page, "per_page": per_page}, timeout=10)
        response.raise_for_status()
        body = response.json()
        rows += body["data"]
        if page >= body["total_pages"]:
            return rows
        page += 1
```

**Pass.** 500 rows with 500 ids; also with `per_page=60`, where the last page has 20 rows; at most 11 requests for 10 pages (one extra empty page is allowed). `per_page` is sent, every request has a timeout, and a 500 on page 2 raises `HTTPError`. **Scaffold fails:** `NotImplementedError`. A loop that never moves on is stopped after 60 requests with a message.

**Check.**

```python file=checks/stage2/test_page_numbers.py
import requests

from checks.conftest import call, load_exercise

module = load_exercise("stage2.page_numbers")


def test_fetches_every_booking(api):
    rows = call(module.fetch_all, api().url)
    assert isinstance(rows, list), "Return a list of bookings."
    assert (len(rows), len({r["id"] for r in rows})) == (500, 500), f"Got {len(rows)} rows, expected 500 different bookings."


def test_last_page_that_is_not_full(api):
    server = api()
    rows = call(module.fetch_all, server.url, per_page=60)
    assert len(rows) == 500, f"With per_page=60 the last page has 20 rows. Got {len(rows)} rows in total, expected 500."
    assert {r["params"].get("per_page") for r in server.requests} == {"60"}, "Send the per_page you were given, not a fixed number."


def test_stops_after_the_last_page(api):
    server = api()
    call(module.fetch_all, server.url)
    assert len(server.requests) <= 11, f"There are 10 pages, but you sent {len(server.requests)} requests."


def test_keeps_timeout_and_status_check(api, timeouts):
    server = api(faults={2: (500, {})})
    error = None
    try:
        call(module.fetch_all, server.url)
    except Exception as e:
        error = e
    assert isinstance(error, requests.HTTPError), "Page 2 answered 500. Call raise_for_status() on every answer, before you read the body."
    assert None not in timeouts, "Pass timeout=10 to every request."
```

**Hints.**

1. Keep a `page` variable. After each answer, decide: was this the last page?
2. Each answer has `total_pages`. Add the rows first, then compare, then add 1 to `page`.
3. Inside `while True`: request, `rows += body["data"]`, `if page >= body["total_pages"]: return rows`, `page += 1`.

### `cursor_pages` (exercise): Follow a cursor

Lesson page: `pagination`.

**Goal.** Page with a cursor, as a generator.

**Scaffold.**

```python file=originals/stage2/cursor_pages.py
"""Exercise: follow a cursor.

GET {base_url}/v2/bookings?limit=100 answers with
    {"data": [...], "next_cursor": "MjAyMC0w..."}
Send that value back as cursor=... to get the next page. On the last page next_cursor is null.

TASK: write iter_bookings(base_url, api_key, limit) as a generator.
- Send the header Authorization: Bearer <api_key>.
- Yield one booking at a time.
- Fetch the next page only when the rows of this page are used up.
- Stop when next_cursor is None.
"""

import requests


def iter_bookings(base_url: str, api_key: str, limit: int = 100):
    # TODO: fetch a page, yield its rows, follow next_cursor
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    print(sum(1 for _ in iter_bookings("http://127.0.0.1:8765", "learn-key")), "bookings")
```

**Solution outline.** A `params` dict that gains `cursor`, `yield from`, return on None.

```python file=solutions/stage2/cursor_pages.py
import requests


def iter_bookings(base_url: str, api_key: str, limit: int = 100):
    params = {"limit": limit}
    headers = {"Authorization": f"Bearer {api_key}"}
    while True:
        response = requests.get(f"{base_url}/v2/bookings", params=params, headers=headers, timeout=10)
        response.raise_for_status()
        body = response.json()
        yield from body["data"]
        if body["next_cursor"] is None:
            return
        params["cursor"] = body["next_cursor"]
```

**Pass.** 500 rows with 500 ids; exactly 5 requests with limit 100, the first without a cursor and the others with 4 different ones; reading 10 rows needs only 1 request. `limit=50` gives 10 requests. **Scaffold fails:** `NotImplementedError`. Building a full list first fails the last check.

**Check.**

```python file=checks/stage2/test_cursor_pages.py
from itertools import islice

from source.api import API_KEY
from checks.conftest import call, load_exercise

module = load_exercise("stage2.cursor_pages")


def test_yields_every_booking_once(api):
    ids = [r["id"] for r in call(module.iter_bookings, api().url, API_KEY)]
    assert (len(ids), len(set(ids))) == (500, 500), f"Got {len(ids)} rows and {len(set(ids))} different ids, expected 500 of each."


def test_follows_next_cursor(api):
    server = api()
    list(call(module.iter_bookings, server.url, API_KEY))
    cursors = [r["params"].get("cursor") for r in server.requests]
    assert len(cursors) == 5, f"500 bookings with limit=100 is 5 requests. You sent {len(cursors)}."
    assert cursors[0] is None and len(set(cursors)) == 5, "Send no cursor first, then the next_cursor of each answer."


def test_fetches_pages_only_when_needed(api):
    server = api()
    first = list(islice(call(module.iter_bookings, server.url, API_KEY), 10))
    assert len(first) == 10 and len(server.requests) == 1, "Reading 10 rows should need 1 request. Use yield instead of building a list."


def test_uses_the_limit(api):
    server = api()
    list(call(module.iter_bookings, server.url, API_KEY, limit=50))
    assert len(server.requests) == 10, f"500 bookings with limit=50 is 10 requests. You sent {len(server.requests)}. Send the limit you were given."
```

**Hints.**

1. Start with `params = {"limit": limit}`. The loop changes only one thing in it.
2. `yield from body["data"]` hands out the rows of a page one by one. Look at `next_cursor` after that.
3. `if body["next_cursor"] is None: return`, else `params["cursor"] = body["next_cursor"]`, and go round again.

### `land_raw` (exercise): Save the raw rows, all or nothing

Lesson page: `pagination`.

**Goal.** Write a file that is either complete or not there.

**Scaffold.**

```python file=originals/stage2/land_raw.py
"""Exercise: save the raw rows to a file, all or nothing.

`rows` yields one booking at a time. The API can fail in the middle, so `rows` can raise an error.

TASK: write land_rows(rows, path).
- Create the folder of `path` if it is missing.
- Write to a temporary file next to it: the same name plus .tmp.
- Write one JSON object per line (JSON Lines).
- When every row is written, move the temporary file to `path` with os.replace.
- Return the number of rows.
If `rows` raises an error, let it go up. Then `path` must be exactly as it was before.
"""

import json
import os
from pathlib import Path


def land_rows(rows, path) -> int:
    path = Path(path)
    # TODO: write to a .tmp file, then move it to path
    raise NotImplementedError


if __name__ == "__main__":
    from source.api import load_day

    print(land_rows(iter(load_day(1)), "work/raw/bookings_day1.jsonl"), "rows written")
```

**Solution outline.** Write to `<name>.tmp`, then `os.replace`.

```python file=solutions/stage2/land_raw.py
import json
import os
from pathlib import Path


def land_rows(rows, path) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    count = 0
    with open(tmp, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            count += 1
    os.replace(tmp, path)
    return count
```

**Pass.** 25 rows come back unchanged, one per line, in a folder that did not exist; a source that fails after 10 rows leaves no file, and leaves an older file untouched. The file gets its name by a move from the `.tmp` name. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage2/test_land_raw.py
import json
import os

import pytest

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage2.land_raw")
ROWS = load_day(1)[:25]


def broken_rows():
    yield from ROWS[:10]
    raise ConnectionError("the API stopped answering")


def test_writes_one_object_per_line(tmp_path):
    path = tmp_path / "raw" / "bookings.jsonl"
    count = call(module.land_rows, iter(ROWS), path)
    assert path.exists(), "The file does not exist. Create the folder and move the .tmp file to `path`."
    assert [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] == ROWS, "Write json.dumps(row) and a newline for each row."
    assert count == 25, "Return the number of rows you wrote."


def test_failed_run_leaves_no_file(tmp_path):
    path = tmp_path / "bookings.jsonl"
    with pytest.raises(ConnectionError):
        call(module.land_rows, broken_rows(), path)
        pytest.fail("`rows` raised an error, but land_rows hid it. Let it go up.")
    assert not path.exists(), "The rows stopped halfway, but the file is there. Write to a .tmp file first."


def test_failed_run_keeps_the_old_file(tmp_path):
    path = tmp_path / "bookings.jsonl"
    path.write_text("old\n")
    with pytest.raises(ConnectionError):
        call(module.land_rows, broken_rows(), path)
    assert path.read_text() == "old\n", "A failed run changed the old file. Replace it only at the end with os.replace()."


def test_moves_the_tmp_file(tmp_path, monkeypatch):
    path, moved = tmp_path / "bookings.jsonl", []
    for name in ("replace", "rename"):
        real = getattr(os, name)
        spy = lambda src, dst, real=real, **kw: (moved.append((str(src), str(dst))), real(src, dst, **kw))[1]
        monkeypatch.setattr(os, name, spy)
        if getattr(module, name, None) is real:  # from os import replace
            monkeypatch.setattr(module, name, spy)
    call(module.land_rows, iter(ROWS), path)
    assert moved == [(f"{path}.tmp", str(path))], "Write to bookings.jsonl.tmp, then move that file to `path` with os.replace."
```

**Hints.**

1. Never open the final path for writing. Open a file next to it.
2. `path.with_name(path.name + ".tmp")` gives the temporary name. `path.parent.mkdir(parents=True, exist_ok=True)` makes the folder.
3. In the loop: `f.write(json.dumps(row, ensure_ascii=False) + "\n")` and `count += 1`. After the `with` block has closed the file: `os.replace(tmp, path)`.

## Stage 3 — Rate limits and retries

**Quiz topics** (`quiz/stage3.yaml`, one question or more each):

1. Which status codes to retry
2. Why 400 and 401 are not retried
3. Exponential backoff
4. What `Retry-After` says
5. Why to cap the wait
6. Jitter
7. Why GET is safe to retry
8. What happens after the last try

### `when_requests_fail` (lesson): When a request fails

**Goal.** The learner can tell a temporary failure from a mistake and knows how long to wait.

**Outline.** (1) Two kinds of failure. Temporary: 429, 500, 502, 503, 504, a timeout, a lost connection. Our mistake: 400, 401, 403, 404. (2) Rate limits: 429 means "slow down". (3) Backoff: wait 1, 2, 4, 8 seconds, with a cap. (4) `Retry-After`: the server says how long, in seconds or as a date. This course uses seconds. (5) Jitter: a random part added to the wait, so a hundred clients do not come back in the same second. The exercises leave it out so that results can be checked. (6) Give up after a few tries, and give up loudly.

**Diagram.** A time line: request, 503, wait 1 s, request, 503, wait 2 s, request, 200. Highlight the growing gaps.

**Worked example.** `python -m source.api --flaky` and seven curl calls to `/bookings?per_page=1` with `-w "%{http_code}\n"`: 200, 200, 200, 503, 200, 200, 429.

### `should_retry` (exercise): Is it worth a second try?

Lesson page: `when_requests_fail`.

**Goal.** Sort status codes into retry and do not retry.

**Scaffold.**

```python file=originals/stage3/should_retry.py
"""Exercise: decide which answers are worth a second try.

TASK: write should_retry(status). `status` is an HTTP status code.
- Return True for 429, 500, 502, 503 and 504: the same request can work a moment later.
- Return False for every other status.
"""


def should_retry(status: int) -> bool:
    # TODO
    raise NotImplementedError
```

**Solution outline.** Membership in a set.

```python file=solutions/stage3/should_retry.py
def should_retry(status: int) -> bool:
    return status in {429, 500, 502, 503, 504}
```

**Pass.** `True` for 429, 500, 502, 503, 504; `False` for 400, 401, 403, 404, 422 and 200. The values must be real booleans. 501 gives `False`. **Scaffold fails:** `NotImplementedError`. `status >= 500` alone fails on 429, `status >= 400` fails on 404.

**Check.**

```python file=checks/stage3/test_should_retry.py
from checks.conftest import call, load_exercise

module = load_exercise("stage3.should_retry")


def test_retries_temporary_failures():
    wrong = [s for s in (429, 500, 502, 503, 504) if call(module.should_retry, s) is not True]
    assert not wrong, f"These can work a moment later, so return True: {wrong}"


def test_does_not_retry_our_mistakes():
    wrong = [s for s in (400, 401, 403, 404, 422, 501) if call(module.should_retry, s) is not False]
    assert not wrong, f"These are not in the list of the task, so return False: {wrong}"


def test_does_not_retry_success():
    assert call(module.should_retry, 200) is False, "200 is a success. Return False."
```

**Hints.**

1. Ask of each code: could the same request work a moment later?
2. The list is short and fixed, so put it in a set and test membership.
3. `return status in {429, 500, 502, 503, 504}`

### `wait_time` (exercise): How long to wait

Lesson page: `when_requests_fail`.

**Goal.** Compute backoff and respect the server's own number.

**Scaffold.**

```python file=originals/stage3/wait_time.py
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
```

**Solution outline.** `retry_after` first, else `min(base * 2 ** (attempt - 1), cap)`.

```python file=solutions/stage3/wait_time.py
def wait_seconds(attempt: int, retry_after: str | None = None, base: float = 1.0, cap: float = 30.0) -> float:
    if retry_after is not None:
        return float(retry_after)
    return min(base * 2 ** (attempt - 1), cap)
```

**Pass.** Attempts 1 to 4 give 1, 2, 4, 8; base 0.5 at attempt 3 gives 2; attempt 10 gives 30; `Retry-After` of `"7"`, `"45"` and `"0"` gives 7, 45 and 0. **Scaffold fails:** `NotImplementedError`. Applying the cap to `Retry-After` fails on 45.

**Check.**

```python file=checks/stage3/test_wait_time.py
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
```

**Hints.**

1. Deal with `retry_after` first. If it is there, nothing else matters.
2. Doubling is a power of two: attempt 1 is 2 to the power 0. `min(a, b)` keeps a value under a limit.
3. `if retry_after is not None: return float(retry_after)`, then `return min(base * 2 ** (attempt - 1), cap)`.

### `polite_clients` (lesson): A client that keeps going

**Goal.** The learner can put retries around a request, by hand and with the library.

**Outline.** (1) The loop: try, decide, wait, try again. (2) Lost connections have no status code: catch `requests.ConnectionError` and `requests.Timeout`. (3) Do not wait after the last try. (4) Pass `sleep` in as an argument, so a test does not wait. (5) The library way: `Session`, `HTTPAdapter` and urllib3's `Retry`. A plain Session does not retry. With `backoff_factor=0.5` the waits are 0, 1, 2, 4 and 8 seconds: the first retry comes at once. When an answer has a `Retry-After` header, it waits that long instead, for any status it retries. When it gives up on a status it raises `requests.exceptions.RetryError`, not `HTTPError`. (6) Retry only GET: repeating a POST could book the room twice.

**Diagram.** A loop as a circle: send, check, wait, with two exits: "200: return the body" and "last try: raise the error".

**Worked example.** `python -m source.api --flaky` with a finished `get_with_retry`: ten pages arrive in about 6 seconds, although some requests failed.

### `get_with_retry` (exercise): A request that survives

Lesson page: `polite_clients`.

**Goal.** Combine the decision, the wait and a limit on tries.

**Scaffold.**

```python file=originals/stage3/get_with_retry.py
"""Exercise: a request that survives a bad moment.

wait_seconds() is written for you.

TASK: write get_json(url, params, max_attempts, sleep).
- GET the url with the params and a timeout of 10 seconds.
- Status in RETRY_STATUS: wait, then try again. Pass the Retry-After header to wait_seconds.
- requests.ConnectionError or requests.Timeout: wait, then try again.
- Any other 4xx or 5xx: raise at once with raise_for_status().
- After max_attempts tries: raise the last error. Do not wait after the last try.
- Success: return the JSON body.
Always wait with sleep(...), not time.sleep(...). The checker passes in a fake one.
"""

import time

import requests

RETRY_STATUS = {429, 500, 502, 503, 504}


def wait_seconds(attempt, retry_after=None):
    return float(retry_after) if retry_after is not None else min(2.0 ** (attempt - 1), 30.0)


def get_json(url: str, params: dict | None = None, max_attempts: int = 5, sleep=time.sleep) -> dict:
    # TODO: try up to max_attempts times
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api --flaky
    for page in range(1, 11):
        body = get_json("http://127.0.0.1:8765/bookings", {"page": page})
        print("page", page, "ok,", len(body["data"]), "rows")
```

**Solution outline.** `for attempt in range(1, max_attempts + 1)`, `try/except` around the request, `continue` after a wait, `raise_for_status()`.

```python file=solutions/stage3/get_with_retry.py
import time

import requests

RETRY_STATUS = {429, 500, 502, 503, 504}


def wait_seconds(attempt, retry_after=None):
    return float(retry_after) if retry_after is not None else min(2.0 ** (attempt - 1), 30.0)


def get_json(url: str, params: dict | None = None, max_attempts: int = 5, sleep=time.sleep) -> dict:
    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.get(url, params=params, timeout=10)
        except (requests.ConnectionError, requests.Timeout):
            if attempt == max_attempts:
                raise
            sleep(wait_seconds(attempt))
            continue
        if response.status_code in RETRY_STATUS and attempt < max_attempts:
            sleep(wait_seconds(attempt, response.headers.get("Retry-After")))
            continue
        response.raise_for_status()
        return response.json()
```

**Pass.** A 200 returns at once with no wait; two 503 answers cause waits `[1, 2]` and then success; `Retry-After: 3` causes a wait of 3; a 400 raises after 1 request and no wait; an API that never recovers raises `HTTPError` after 4 requests and 3 waits; one dropped connection is retried after 1 second. Every request has a timeout, a read timeout is retried like a dropped connection, and a connection that never comes back raises after the last try. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage3/test_get_with_retry.py
import pytest
import requests

from checks.conftest import call, load_exercise

module = load_exercise("stage3.get_with_retry")
DOWN = (503, {})


def test_success_needs_no_wait(api, sleeps, timeouts):
    server = api()
    body = call(module.get_json, f"{server.url}/bookings", {"per_page": 5}, sleep=sleeps.append)
    assert len(body["data"]) == 5 and sleeps == [], "A 200 should return the JSON body right away."
    assert None not in timeouts, "Pass timeout=10. Without it, requests can wait forever."


def test_retries_until_it_works(api, sleeps):
    server = api(faults={1: DOWN, 2: DOWN})
    body = call(module.get_json, f"{server.url}/bookings", sleep=sleeps.append)
    assert body and body["total"] == 500, "After two 503 answers the third request works. Return its body."
    assert sleeps == [1, 2], f"You waited {sleeps}, expected [1, 2]. Call sleep(wait_seconds(attempt)) between tries."


def test_waits_as_long_as_the_server_says(api, sleeps):
    server = api(faults={1: (429, {"Retry-After": "3"})})
    call(module.get_json, f"{server.url}/bookings", sleep=sleeps.append)
    assert sleeps == [3], f"The 429 said Retry-After: 3, but you waited {sleeps}."


def test_does_not_retry_a_bad_request(api, sleeps):
    server = api()
    with pytest.raises(requests.HTTPError):
        call(module.get_json, f"{server.url}/bookings", {"page": "x"}, sleep=sleeps.append)
        pytest.fail("The API answered 400 and no error was raised. Call raise_for_status().")
    assert len(server.requests) == 1 and sleeps == [], "A 400 is our mistake. Raise at once, with no retry."


def test_gives_up(api, sleeps):
    server = api(faults={n: DOWN for n in range(1, 50)})
    with pytest.raises(requests.HTTPError):
        call(module.get_json, f"{server.url}/bookings", max_attempts=4, sleep=sleeps.append)
        pytest.fail("The API never recovered, but no error was raised. Call raise_for_status() on the last answer.")
    assert len(server.requests) == 4, f"max_attempts=4, but you sent {len(server.requests)} requests."
    assert len(sleeps) == 3, f"You slept {len(sleeps)} times. Do not sleep after the last attempt."


@pytest.mark.parametrize("error", [requests.ConnectionError, requests.ReadTimeout])
def test_retries_a_lost_connection(api, sleeps, monkeypatch, error):
    server = api()
    real, tries = requests.Session.request, []

    def flaky(self, method, url, **kwargs):
        tries.append(url)
        if len(tries) == 1:
            raise error("no answer")
        return real(self, method, url, **kwargs)

    monkeypatch.setattr(requests.Session, "request", flaky)
    body = None
    try:
        body = call(module.get_json, f"{server.url}/bookings", sleep=sleeps.append)
    except requests.RequestException:
        pass
    if body is None:
        pytest.fail("One request got no answer and your code gave up. Catch requests.ConnectionError and requests.Timeout, then try again.")
    assert body["total"] == 500 and sleeps == [1], "After a lost connection, wait and try again."


def test_gives_up_on_a_lost_connection(sleeps, monkeypatch):
    def down(self, method, url, **kwargs):
        raise requests.ConnectionError("no answer")

    monkeypatch.setattr(requests.Session, "request", down)
    with pytest.raises(requests.ConnectionError):
        call(module.get_json, "http://127.0.0.1:1/bookings", max_attempts=3, sleep=sleeps.append)
        pytest.fail("The connection never came back, but no error was raised. Raise it again after the last try.")
    assert sleeps == [1, 2], f"3 tries need 2 waits, 1 and 2 seconds. You waited {sleeps}."
```

**Hints.**

1. Write a `for` loop over the attempts. Inside it there are three endings: return, raise, or wait and `continue`.
2. Wait only if the status is in `RETRY_STATUS` and `attempt < max_attempts`. In every other case call `raise_for_status()` and return the body: that covers success, our own mistakes and the last failed try.
3. In the `except (requests.ConnectionError, requests.Timeout):` block: `if attempt == max_attempts: raise`, then `sleep(wait_seconds(attempt))` and `continue`. After it: `if response.status_code in RETRY_STATUS and attempt < max_attempts: sleep(wait_seconds(attempt, response.headers.get("Retry-After")))` and `continue`.

### `session_retry` (exercise): Let the library retry

Lesson page: `polite_clients`.

**Goal.** Configure retries once, for every request of a session.

**Scaffold.**

```python file=originals/stage3/session_retry.py
"""Exercise: let the library retry.

requests can retry by itself with a Retry policy from urllib3, its own dependency.

TASK: write make_session().
- Build a Retry with total=5, backoff_factor=0.5, status_forcelist of 429, 500, 502, 503
  and 504, and allowed_methods of only GET.
- Create a requests.Session and mount an HTTPAdapter with that policy
  on both "http://" and "https://".
- Return the session.
"""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry


def make_session() -> requests.Session:
    # TODO
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api --flaky
    session = make_session()
    for page in range(1, 11):
        answer = session.get("http://127.0.0.1:8765/bookings", params={"page": page}, timeout=10)
        print("page", page, answer.status_code)
```

**Solution outline.** `Retry`, `HTTPAdapter`, two `mount` calls.

```python file=solutions/stage3/session_retry.py
import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry


def make_session() -> requests.Session:
    retry = Retry(total=5, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET"])
    session = requests.Session()
    session.mount("http://", HTTPAdapter(max_retries=retry))
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session
```

**Pass.** For an `http://` and an `https://` address the session's adapter has total 5, backoff factor 0.5 and the five codes; only GET is retried; one 503 is survived with 2 requests. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage3/test_session_retry.py
import requests

from checks.conftest import call, load_exercise

module = load_exercise("stage3.session_retry")


def retry_for(url):
    session = call(module.make_session)
    assert isinstance(session, requests.Session), "Return a requests.Session."
    return session.get_adapter(url).max_retries


def test_policy():
    for url in ("http://example.com", "https://example.com"):
        retry = retry_for(url)
        assert retry.total == 5, f"{url} has total={retry.total}, expected 5. Mount the adapter on http:// and https://."
        assert set(retry.status_forcelist or ()) == {429, 500, 502, 503, 504}, "status_forcelist should be 429, 500, 502, 503 and 504."
        assert retry.backoff_factor == 0.5, "Set backoff_factor=0.5."


def test_only_get_is_retried():
    assert {m.upper() for m in retry_for("http://example.com").allowed_methods or ()} == {"GET"}, "Set allowed_methods=[\"GET\"]."


def test_survives_a_failure(api):
    server = api(faults={1: (503, {})})
    response = call(module.make_session).get(f"{server.url}/bookings", timeout=10)
    assert response.status_code == 200 and len(server.requests) == 2, "One 503 should be retried by the session itself."
```

**Hints.**

1. Three objects, one inside the other: a Retry goes into an HTTPAdapter, and the adapter is mounted on a Session.
2. `session.mount("https://", adapter)` uses the adapter for every address that starts with that text. Do it for `http://` too.
3. `Retry(total=5, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET"])`, then `HTTPAdapter(max_retries=retry)`.

## Stage 4 — Full and incremental loads

**Quiz topics** (`quiz/stage4.yaml`, one question or more each):

1. Full compared to incremental, and when full is the better choice
2. What a cursor field must do
3. `created_at` compared to `updated_at`
4. Why `>=` and not `>`
5. What the first run does
6. When to save the state
7. Why a failed full load must keep the old table
8. What an incremental load cannot see

### `full_or_incremental` (lesson): All of it, or only the changes

**Goal.** The learner can choose between a full and an incremental load.

**Outline.** (1) Full load: fetch everything, replace the table. Simple, repairs itself, sees deletes. (2) Its price grows with the table: 100 million bookings with 10,000 new ones a day means moving 10,000 times too much. (3) Incremental load: fetch only what changed. Cheap, but you must remember where you stopped, handle updates, and you miss deletes. (4) Rule of thumb: small tables (listings) full, large ones (bookings) incremental. (5) Replace safely: fill a new table, then swap inside a transaction. If the load fails, yesterday's table is still there.

**Diagram.** Two trucks: the full one carries 540 rows on day 2, the incremental one 68. Highlight 68.

**Worked example.** Day 2 of this course's source: a full load moves 540 rows, an incremental one 68, for 65 bookings that are new or changed.

### `full_refresh` (exercise): Replace a table safely

Lesson page: `full_or_incremental`.

**Goal.** Swap a finished table in, so readers never see half a load.

**Scaffold.**

```python file=originals/stage4/full_refresh.py
"""Exercise: replace a whole table safely.

`rows` can fail halfway, because it comes from the API. The old table must survive that.

TASK: write full_refresh(conn, rows).
- Load the rows into a new table, raw_bookings_new. Start with an empty one every time.
- When all rows are in, swap in one transaction: BEGIN, drop raw_bookings,
  rename raw_bookings_new to raw_bookings, COMMIT.
- Return the number of rows in raw_bookings.

Two helpers are ready:
    create_bookings_table(conn, "name")    creates an empty table for bookings, if it is missing
    insert_bookings(conn, "name", rows)    appends the rows
"""

from source.warehouse import create_bookings_table, insert_bookings


def full_refresh(conn, rows) -> int:
    # TODO: fill raw_bookings_new, then swap
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    from source.client import fetch_bookings
    from source.warehouse import connect

    print(full_refresh(connect(), fetch_bookings("http://127.0.0.1:8765")), "rows in raw_bookings")
```

**Solution outline.** Drop and create `raw_bookings_new`, insert, then `BEGIN`, drop, rename, `COMMIT`.

```python file=solutions/stage4/full_refresh.py
from source.warehouse import create_bookings_table, insert_bookings


def full_refresh(conn, rows) -> int:
    conn.execute("DROP TABLE IF EXISTS raw_bookings_new")
    create_bookings_table(conn, "raw_bookings_new")
    insert_bookings(conn, "raw_bookings_new", rows)
    conn.execute("BEGIN")
    conn.execute("DROP TABLE IF EXISTS raw_bookings")
    conn.execute("ALTER TABLE raw_bookings_new RENAME TO raw_bookings")
    conn.execute("COMMIT")
    return conn.execute("SELECT count(*) FROM raw_bookings").fetchone()[0]
```

**Pass.** Day 1 gives 500; day 3 after it gives 567 without booking 77; a source that fails after 100 rows leaves the 500 old rows; after a load that broke on a bad row, the next load gives 500 and not 550. When the RENAME fails and the transaction is rolled back, the old table is still there. **Scaffold fails:** `NotImplementedError`. Catches `DELETE` before the fetch, appending, and leftovers in the new table.

**Check.**

```python file=checks/stage4/test_full_refresh.py
import duckdb
import pytest

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage4.full_refresh")


def ids(conn):
    return [r[0] for r in conn.execute("SELECT id FROM raw_bookings ORDER BY id").fetchall()]


def broken_rows():
    yield from load_day(3)[:100]
    raise ConnectionError("the API stopped answering")


def test_first_load(conn):
    assert call(module.full_refresh, conn, load_day(1)) == 500, "Return the number of rows in raw_bookings: 500."
    assert len(ids(conn)) == 500, "raw_bookings should hold the 500 bookings of day 1."


def test_second_load_replaces_the_first(conn):
    call(module.full_refresh, conn, load_day(1))
    call(module.full_refresh, conn, load_day(3))
    now = ids(conn)
    assert len(now) == len(set(now)), "The second load added to the first. A full refresh replaces everything."
    assert len(now) == 567 and 77 not in now, "After day 3 there should be 567 bookings, without the deleted booking 77."


def test_failed_load_keeps_the_old_table(conn):
    call(module.full_refresh, conn, load_day(1))
    with pytest.raises(ConnectionError):
        call(module.full_refresh, conn, broken_rows())
        pytest.fail("`rows` raised an error, but full_refresh hid it. Let it go up.")
    assert len(ids(conn)) == 500, "The new load failed halfway and the old rows are gone. Fill a new table first, then swap."


class BreaksAtRename:
    """The connection, but the RENAME of the swap fails."""

    def __init__(self, conn):
        self.conn = conn

    def __getattr__(self, name):
        return getattr(self.conn, name)

    def execute(self, sql, *args):
        if "RENAME" in str(sql).upper():
            raise duckdb.Error("simulated failure")
        return self.conn.execute(sql, *args)


def test_swap_is_one_transaction(conn):
    call(module.full_refresh, conn, load_day(1))
    try:
        call(module.full_refresh, BreaksAtRename(conn), load_day(3))
    except duckdb.Error:
        pass
    try:
        conn.execute("ROLLBACK")
    except duckdb.Error:
        pass  # no open transaction
    found = conn.execute("SELECT count(*) FROM duckdb_tables() WHERE table_name = 'raw_bookings'").fetchone()[0]
    assert found == 1, "The swap stopped halfway and raw_bookings is gone. Put DROP and RENAME between BEGIN and COMMIT."


def test_works_again_after_a_failure(conn):
    rows = load_day(1)
    with pytest.raises(duckdb.Error):
        call(module.full_refresh, conn, rows[:50] + [{**rows[50], "amount": "n/a"}])
    assert call(module.full_refresh, conn, load_day(1)) == 500, "A load after a failed one should give 500 rows. Start with an empty new table."
```

**Hints.**

1. Leave `raw_bookings` alone until the new table is complete.
2. A failed run can leave rows behind in `raw_bookings_new`. Drop that table first, then create it with the helper.
3. After the insert: `conn.execute("BEGIN")`, `DROP TABLE IF EXISTS raw_bookings`, `ALTER TABLE raw_bookings_new RENAME TO raw_bookings`, `conn.execute("COMMIT")`.

### `cursors_and_state` (lesson): Remember where you stopped

**Goal.** The learner can explain cursor field, watermark and state, and the order of the steps.

**Outline.** (1) The cursor field: a column that grows whenever a row changes. `updated_at` works. `created_at` misses changes to old bookings. `id` misses them too. (2) The watermark: the largest value you have loaded. (3) Ties: booking 501 was saved in the same second as the watermark, after the first run. Asking for "later than" loses it forever. Ask for "from this second on" and accept that a few rows come twice. (4) State: keep the watermark in a table, one row per stream. The stream is the primary key, and `INSERT OR REPLACE` overwrites its row. (5) The order: read state, fetch, load, save state. Saving first loses rows when the load fails. (6) Use the largest `updated_at` you received, not the clock of your computer. (7) First run: no state, so fetch everything.

**Diagram.** A time line of `updated_at` with a mark at 23:59:30. Bookings 498, 499 and 500 on the mark, 501 also on the mark but arriving later (blue circle). Two arrows: "> misses 501", ">= gets it".

**Worked example.** `curl -H "Authorization: Bearer learn-key" "http://127.0.0.1:8765/v2/bookings?limit=3&updated_since=2020-01-10T23:59:30Z"` on day 2 returns 498, 499 and 500 first, and 501 on the next page.

### `new_watermark` (exercise): Find the new watermark

Lesson page: `cursors_and_state`.

**Goal.** Compute the next cursor for every case.

**Scaffold.**

```python file=originals/stage4/new_watermark.py
"""Exercise: find the new watermark.

updated_at is text such as "2020-01-10T23:59:30Z". In this format, a later time is also
a larger string, so you can compare the values as they are.

TASK: write new_watermark(rows, previous).
- Return the largest updated_at of the rows. They are not always in order.
- No rows: return previous.
- previous is None on the first run.
- Never return a value older than previous.
"""


def new_watermark(rows: list[dict], previous: str | None) -> str | None:
    # TODO
    raise NotImplementedError
```

**Solution outline.** `max(..., default=None)`, then compare with `previous`.

```python file=solutions/stage4/new_watermark.py
def new_watermark(rows: list[dict], previous: str | None) -> str | None:
    newest = max((row["updated_at"] for row in rows), default=None)
    if newest is None:
        return previous
    if previous is None:
        return newest
    return max(newest, previous)
```

**Pass.** Takes the largest value from rows that are not in order; works with `previous=None`; no rows returns `previous` (also None); never goes back. **Scaffold fails:** `NotImplementedError`. `rows[-1]` fails because the largest is in the middle.

**Check.**

```python file=checks/stage4/test_new_watermark.py
from checks.conftest import call, load_exercise

module = load_exercise("stage4.new_watermark")
ROWS = [{"id": 1, "updated_at": "2020-01-10T08:00:00Z"}, {"id": 2, "updated_at": "2020-01-11T09:30:00Z"},
        {"id": 3, "updated_at": "2020-01-09T23:00:00Z"}]


def test_takes_the_newest_updated_at():
    got = call(module.new_watermark, ROWS, "2020-01-08T00:00:00Z")
    assert got == "2020-01-11T09:30:00Z", f"Got {got!r}. Rows can come in any order: take the largest updated_at."


def test_first_run():
    assert call(module.new_watermark, ROWS, None) == "2020-01-11T09:30:00Z", "previous is None on the first run."


def test_no_rows_keeps_the_old_one():
    assert call(module.new_watermark, [], "2020-01-08T00:00:00Z") == "2020-01-08T00:00:00Z", "No new rows: keep previous."
    assert call(module.new_watermark, [], None) is None, "No rows and no previous value: return None."


def test_never_moves_back():
    got = call(module.new_watermark, ROWS, "2020-01-12T00:00:00Z")
    assert got == "2020-01-12T00:00:00Z", f"previous was newer than every row, but you returned {got!r}."
```

**Hints.**

1. There are four cases: rows or no rows, previous or no previous.
2. `max(values, default=None)` does not fail on an empty list. Handle the None cases before you compare.
3. `newest = max((row["updated_at"] for row in rows), default=None)`. If `newest` is None return `previous`; if `previous` is None return `newest`; else return `max(newest, previous)`.

### `state_table` (exercise): Save and read the state

Lesson page: `cursors_and_state`.

**Goal.** Keep one row of state per stream.

**Scaffold.**

```python file=originals/stage4/state_table.py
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
```

**Solution outline.** A primary key and `INSERT OR REPLACE`.

```python file=solutions/stage4/state_table.py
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
```

**Pass.** An unknown stream gives None on an empty database; a written value comes back; a second write leaves one row with the new value; two streams stay apart. Both streams read back their own value. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage4/test_state_table.py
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
```

**Hints.**

1. `fetchone()` returns None when there is no row. Check that before you take `[0]`.
2. A plain INSERT fails on the second write, because `stream` is the primary key. DuckDB has `INSERT OR REPLACE`.
3. `SELECT cursor_value FROM _ingest_state WHERE stream = ?` with `[stream]`, and `INSERT OR REPLACE INTO _ingest_state VALUES (?, ?)` with `[stream, cursor_value]`.

### `incremental_load` (exercise): Load only what changed

Lesson page: `cursors_and_state`.

**Goal.** Put state, fetch and load in the right order.

**Scaffold.**

```python file=originals/stage4/incremental_load.py
"""Exercise: load only what changed.

TASK: write incremental_load(conn, base_url).
- Read the saved watermark of the stream "bookings".
- Fetch the bookings that changed since then. On the first run the watermark is None: fetch all.
- Append the rows to the table raw_bookings_log. Create it if it is missing.
- Save the largest updated_at of these rows as the new watermark, after the insert.
  If no rows came back, leave the watermark alone.
- Return how many rows you fetched.

Finished helpers (open source/client.py and source/warehouse.py to read them):
    fetch_bookings(base_url, since=...)
    create_bookings_table(conn, table), insert_bookings(conn, table, rows)
    read_state(conn, stream), write_state(conn, stream, value)
"""

from source.client import fetch_bookings
from source.warehouse import create_bookings_table, insert_bookings, read_state, write_state


def incremental_load(conn, base_url: str) -> int:
    # TODO: read state, fetch, append, write state
    raise NotImplementedError


if __name__ == "__main__":  # run it with the API on --day 1, then again with --day 2
    from source.warehouse import connect

    print(incremental_load(connect(), "http://127.0.0.1:8765"), "rows fetched")
```

**Solution outline.** Five calls to the helpers, state last.

```python file=solutions/stage4/incremental_load.py
from source.client import fetch_bookings
from source.warehouse import create_bookings_table, insert_bookings, read_state, write_state


def incremental_load(conn, base_url: str) -> int:
    since = read_state(conn, "bookings")
    rows = fetch_bookings(base_url, since=since)
    create_bookings_table(conn, "raw_bookings_log")
    insert_bookings(conn, "raw_bookings_log", rows)
    if rows:
        write_state(conn, "bookings", max(row["updated_at"] for row in rows))
    return len(rows)
```

**Pass.** The first run fetches 500 and sends no `updated_since`; on day 2 the first request sends `updated_since=2020-01-10T23:59:30Z` and 68 rows come back; booking 501 is in the log; after day 2, a run with nothing new fetches 1 row, the one on the watermark (a rerun on day 1 fetches 3, the ties). The log holds 568 rows after day 2. A failed insert (day 4) and an empty answer leave the watermark alone. **Scaffold fails:** `NotImplementedError`. Adding a second to the watermark loses 501.

**Check.**

```python file=checks/stage4/test_incremental_load.py
import duckdb
import pytest

from source.warehouse import read_state
from checks.conftest import call, load_exercise

module = load_exercise("stage4.incremental_load")


def test_first_run_takes_everything(api, conn):
    server = api()
    assert call(module.incremental_load, conn, server.url) == 500, "The first run should fetch all 500 bookings."
    assert "updated_since" not in server.requests[0]["params"], "There is no state yet, so ask with since=None."


def test_second_run_takes_only_changes(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    before = len(server.requests)
    server.set_day(2)
    fetched = call(module.incremental_load, conn, server.url)
    assert server.requests[before]["params"].get("updated_since") == "2020-01-10T23:59:30Z", "Pass the saved watermark as since."
    assert fetched == 68, f"The second run fetched {fetched} rows, expected 68."


def test_row_with_the_same_second_is_not_lost(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    server.set_day(2)
    call(module.incremental_load, conn, server.url)
    n = conn.execute("SELECT count(*) FROM raw_bookings_log WHERE id = 501").fetchone()[0]
    assert n == 1, "Booking 501 is missing. It has the same updated_at as the saved watermark. Do not add a second to it."
    total = conn.execute("SELECT count(*) FROM raw_bookings_log").fetchone()[0]
    assert total == 568, f"The log has {total} rows, expected 500 + 68. Append to it, and never empty it."


def test_run_with_nothing_new(api, conn):
    server = api(day=2)
    call(module.incremental_load, conn, server.url)
    assert call(module.incremental_load, conn, server.url) == 1, "Nothing changed, so only the row on the watermark comes back."


def test_failed_insert_does_not_move_the_watermark(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    server.set_day(4)  # two amounts are "n/a", so the insert fails
    with pytest.raises(duckdb.Error):
        call(module.incremental_load, conn, server.url)
        pytest.fail("The insert failed, but your function hid the error. Let it go up.")
    assert read_state(conn, "bookings") == "2020-01-10T23:59:30Z", "The insert failed, but the watermark moved. Save the state after the insert."


def test_no_rows_at_all(api, conn):
    server = api()
    call(module.incremental_load, conn, server.url)
    server.rows = []
    failed = False
    try:
        got = call(module.incremental_load, conn, server.url)
    except (TypeError, ValueError, IndexError):
        failed = True
    assert not failed, "No rows came back and your code failed. Take the largest updated_at only if there are rows."
    assert got == 0 and read_state(conn, "bookings") == "2020-01-10T23:59:30Z", "No rows came back: return 0 and leave the watermark alone."
```

**Hints.**

1. The task lists the steps in order. Each one is a single call to a helper.
2. `read_state(conn, "bookings")` gives None on the first run, and `fetch_bookings(base_url, since=None)` fetches everything. You need no special case.
3. `rows = fetch_bookings(base_url, since=read_state(conn, "bookings"))`, then create the table, insert, and `if rows: write_state(conn, "bookings", max(r["updated_at"] for r in rows))`. Return `len(rows)`.

## Stage 5 — Loads you can repeat

**Quiz topics** (`quiz/stage5.yaml`, one question or more each):

1. What idempotent means
2. Why appending twice doubles a sum
3. The role of a key
4. Keeping the latest version with a window function
5. When delete and insert fits better than merge
6. Why rows and state share a transaction
7. What a lookback window catches
8. Why deletes need another method

### `idempotent_loads` (lesson): Running twice must be safe

**Goal.** The learner knows three ways to make a load repeatable.

**Outline.** (1) Every pipeline runs twice one day: a retry, a rerun, a backfill. Idempotent means that the second run changes nothing. (2) Appending doubles rows, and then the revenue. (3) Way 1: append to a log, keep the latest version with `QUALIFY row_number() ... = 1`. (4) Way 2: `MERGE INTO` on a key. One row per key in the batch first: with two new rows for one id, MERGE inserts both, or fails if the table has a primary key. With two batch rows for an id that exists, there is no error: one is kept, possibly the older. (5) Way 3: delete a day and insert it again, for rows without `updated_at`. Values go in as parameters (`?`), also the path in `read_json(?)`. (6) A transaction: `BEGIN`, work, `COMMIT`, and `ROLLBACK` when something fails. After an error DuckDB refuses everything until `ROLLBACK`: `Current transaction is aborted (please ROLLBACK)`. (7) Put the state in the same transaction as the rows.

**Diagram.** One batch loaded twice in two ways. Append: 44 rows, then 88 (highlighted). Merge: 44, then 44.

**Worked example.** `bookings` has 401 as paid. The batch has 401 as cancelled with a later `updated_at`, and a new 502. After the merge: 401 cancelled, 502 inserted. Running it again changes nothing.

### `dedupe_latest` (exercise): Keep the latest version

Lesson page: `idempotent_loads`.

**Goal.** Reduce a log to one row per booking.

**Scaffold.**

```python file=originals/stage5/dedupe_latest.py
"""Exercise: keep the latest version of each booking.

raw_bookings_log has every version you ever fetched, so a booking can be there many times.
It has the columns of a booking plus batch_id: 1 for the first load, 2 for the second, and so on.
The checker creates it for you.

TASK: write SQL that creates the table stg_bookings with one row per id.
- Keep the row with the latest updated_at.
- If two rows of a booking have the same updated_at, keep the one with the highest batch_id.
"""

LATEST_BOOKINGS = """
-- your SQL here
"""
```

**Solution outline.** `QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC, batch_id DESC) = 1`.

```python file=solutions/stage5/dedupe_latest.py
LATEST_BOOKINGS = """
CREATE OR REPLACE TABLE stg_bookings AS
SELECT *
FROM raw_bookings_log
QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC, batch_id DESC) = 1;
"""
```

**Pass.** 540 rows with 540 ids; every status equals the source on day 2; booking 44, which came twice with the same `updated_at`, has the amount of batch 3 (1300000). Batch 4 replays an old version of booking 401, so ordering by batch alone fails. **Scaffold fails:** the SQL is empty. Catches a missing tie-break.

**Check.**

```python file=checks/stage5/test_dedupe_latest.py
from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import load_exercise, run_sql

module = load_exercise("stage5.dedupe_latest")


def prepare(conn):
    create_bookings_table(conn, "raw_bookings_log")
    conn.execute("ALTER TABLE raw_bookings_log ADD COLUMN batch_id INTEGER")
    day2 = [r for r in load_day(2) if r["updated_at"] >= "2020-01-10T23:59:30Z"]
    fixed = [{**load_day(1)[43], "amount": 1_300_000}]
    for batch, rows in ((1, load_day(1)), (3, fixed), (4, load_day(1)[400:401]), (2, day2)):  # not in order, and 4 is a replay
        insert_bookings(conn, "raw_bookings_log", rows)
        conn.execute("UPDATE raw_bookings_log SET batch_id = ? WHERE batch_id IS NULL", [batch])
    run_sql(conn, module, "LATEST_BOOKINGS")
    return conn


def test_one_row_per_booking(conn):
    table = prepare(conn)
    n = table.execute("SELECT count(*), count(DISTINCT id) FROM stg_bookings").fetchone()
    assert n == (540, 540), f"stg_bookings has {n[0]} rows and {n[1]} different ids, expected 540 of each."


def test_keeps_the_newest_version(conn):
    table = prepare(conn)
    want = {r["id"]: r["status"] for r in load_day(2)}
    got = dict(table.execute("SELECT id, status FROM stg_bookings").fetchall())
    wrong = sorted(i for i in want if got.get(i) != want[i])
    assert not wrong, f"{len(wrong)} bookings have an old status, for example {wrong[:3]}. Order by updated_at DESC first, then batch_id DESC."


def test_breaks_ties_with_the_batch(conn):
    table = prepare(conn)
    amount = table.execute("SELECT amount FROM stg_bookings WHERE id = 44").fetchone()[0]
    assert amount == 1_300_000, "Booking 44 came twice with the same updated_at. Keep the row with the highest batch_id."
```

**Hints.**

1. Number the versions of each booking from newest to oldest, then keep number 1.
2. `row_number() OVER (PARTITION BY id ORDER BY ...)` does the numbering. `QUALIFY` filters on a window function, like `HAVING` does for groups.
3. `CREATE OR REPLACE TABLE stg_bookings AS SELECT * FROM raw_bookings_log QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC, batch_id DESC) = 1`

### `merge_upsert` (exercise): Merge a batch into a table

Lesson page: `idempotent_loads`.

**Goal.** Write an upsert that is safe to repeat and to replay.

**Scaffold.**

```python file=originals/stage5/merge_upsert.py
"""Exercise: merge a batch into a table.

bookings and new_bookings both have the columns id, status, amount, updated_at.
new_bookings holds one batch, with one row per id. (It has a few more columns. Ignore them.)

TASK: write one MERGE INTO statement that puts new_bookings into bookings.
- Match on id.
- Known id: update status, amount and updated_at, but only if the new row is
  not older than the stored one.
- New id: insert it.
"""

MERGE_BOOKINGS = """
-- your SQL here
"""
```

**Solution outline.** `MERGE INTO ... USING ... ON`, a guarded `WHEN MATCHED AND`, `WHEN NOT MATCHED`.

```python file=solutions/stage5/merge_upsert.py
MERGE_BOOKINGS = """
MERGE INTO bookings AS t
USING new_bookings AS s
ON t.id = s.id
WHEN MATCHED AND s.updated_at >= t.updated_at THEN
    UPDATE SET status = s.status, amount = s.amount, updated_at = s.updated_at
WHEN NOT MATCHED THEN
    INSERT (id, status, amount, updated_at) VALUES (s.id, s.status, s.amount, s.updated_at);
"""
```

**Pass.** Day 1 into an empty table gives 500 rows, the day 2 changes give 540 with 401 cancelled; the same batch again changes nothing; replaying day 1 afterwards changes nothing. The same `updated_at` with a new amount is taken over, which catches `>`. **Scaffold fails:** the SQL is empty. Without the guard on `updated_at` the replay brings old values back.

**Check.**

```python file=checks/stage5/test_merge_upsert.py
from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import load_exercise, run_sql

module = load_exercise("stage5.merge_upsert")
CHANGES = [r for r in load_day(2) if r["updated_at"] >= "2020-01-10T23:59:30Z"]


def merge(conn, rows):
    conn.execute("DROP TABLE IF EXISTS new_bookings")
    create_bookings_table(conn, "new_bookings")
    insert_bookings(conn, "new_bookings", rows)
    run_sql(conn, module, "MERGE_BOOKINGS")


def prepare(conn):
    conn.execute("CREATE TABLE bookings (id BIGINT, status VARCHAR, amount BIGINT, updated_at TIMESTAMP)")
    merge(conn, load_day(1))
    return conn


def state(conn):
    return conn.execute("SELECT id, status, amount, updated_at::VARCHAR FROM bookings ORDER BY id").fetchall()


def test_inserts_new_and_updates_old(conn):
    table = prepare(conn)
    assert len(state(table)) == 500, "Merging day 1 into an empty table should insert 500 rows."
    merge(table, CHANGES)
    rows = {r[0]: r[1] for r in state(table)}
    assert len(state(table)) == 540, f"After the day 2 changes there are {len(state(table))} rows, expected 540."
    assert rows[401] == "cancelled", "Booking 401 changed on day 2. WHEN MATCHED should update its status."


def test_running_twice_changes_nothing(conn):
    table = prepare(conn)
    merge(table, CHANGES)
    once = state(table)
    merge(table, CHANGES)
    assert state(table) == once, "The same batch twice changed the table. A merge must be safe to repeat."


def test_old_batch_does_not_win(conn):
    table = prepare(conn)
    merge(table, CHANGES)
    newest = state(table)
    merge(table, load_day(1))
    assert state(table) == newest, "Replaying day 1 undid newer changes. Update only when s.updated_at >= t.updated_at."


def test_same_time_is_not_older(conn):
    table = prepare(conn)
    merge(table, [{**load_day(1)[43], "amount": 1_300_000}])
    amount = table.execute("SELECT amount FROM bookings WHERE id = 44").fetchone()[0]
    assert amount == 1_300_000, "Booking 44 came again with the same updated_at and a new amount. Use >=, not >, and update amount too."
```

**Hints.**

1. A MERGE has three parts: how to match, what to do with a match, what to do without one.
2. A condition can follow the word MATCHED: `WHEN MATCHED AND s.updated_at >= t.updated_at THEN UPDATE SET ...`.
3. `MERGE INTO bookings AS t USING new_bookings AS s ON t.id = s.id`, then `WHEN MATCHED AND s.updated_at >= t.updated_at THEN UPDATE SET status = s.status, amount = s.amount, updated_at = s.updated_at`, then `WHEN NOT MATCHED THEN INSERT (id, status, amount, updated_at) VALUES (s.id, s.status, s.amount, s.updated_at)`.

### `replace_day` (exercise): Reload one day

Lesson page: `idempotent_loads`.

**Goal.** Delete and insert one day inside a transaction.

**Scaffold.**

```python file=originals/stage5/replace_day.py
"""Exercise: reload one day without doubling it.

There is one payment file per day: data/files/payments_<day>.jsonl. A payment never changes,
so there is no updated_at. To load a day again, delete that day and insert it again.
The table raw_payments(payment_id, booking_id, amount, paid_on DATE) exists already.

TASK: write replace_day(conn, day). `day` is text such as "2020-01-11".
- In one transaction: delete the rows with that paid_on, then insert the rows of the file
  with paid_on set to the day.
- If anything fails, ROLLBACK and raise the error again.
- Return how many rows raw_payments has for that day.
"""


def replace_day(conn, day: str) -> int:
    path = f"data/files/payments_{day}.jsonl"
    # TODO: BEGIN, DELETE, INSERT ... SELECT ... FROM read_json(?), COMMIT
    raise NotImplementedError
```

**Solution outline.** `BEGIN`, `DELETE`, `INSERT ... SELECT ... FROM read_json(?)`, `COMMIT`, with `ROLLBACK` and `raise` on error.

```python file=solutions/stage5/replace_day.py
def replace_day(conn, day: str) -> int:
    path = f"data/files/payments_{day}.jsonl"
    conn.execute("BEGIN")
    try:
        conn.execute("DELETE FROM raw_payments WHERE paid_on = CAST(? AS DATE)", [day])
        conn.execute(
            """
            INSERT INTO raw_payments (payment_id, booking_id, amount, paid_on)
            SELECT payment_id, booking_id, amount, CAST(? AS DATE)
            FROM read_json(?, format = 'newline_delimited')
            """,
            [day, path],
        )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    return conn.execute("SELECT count(*) FROM raw_payments WHERE paid_on = CAST(? AS DATE)", [day]).fetchone()[0]
```

**Pass.** 2020-01-11 gives 44 rows and returns 44; loading it twice still gives 44; loading 2020-01-10 (39 rows) and 2020-01-11 keeps both; for a day without a file the call raises, that day's old row is still there, and the connection works. An insert that fails after the DELETE brings the old rows of that day back. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage5/test_replace_day.py
import pytest

from checks.conftest import call, load_exercise

module = load_exercise("stage5.replace_day")


@pytest.fixture
def table(conn):
    conn.execute("CREATE TABLE raw_payments (payment_id VARCHAR, booking_id BIGINT, amount BIGINT, paid_on DATE)")
    return conn


def per_day(conn):
    return dict(conn.execute("SELECT paid_on::VARCHAR, count(*) FROM raw_payments GROUP BY 1").fetchall())


def test_loads_a_day(table):
    assert call(module.replace_day, table, "2020-01-11") == 44, "Return the number of rows for that day: 44."
    assert per_day(table) == {"2020-01-11": 44}, "raw_payments should hold the 44 payments of 2020-01-11."


def test_second_run_does_not_double(table):
    call(module.replace_day, table, "2020-01-11")
    call(module.replace_day, table, "2020-01-11")
    assert per_day(table) == {"2020-01-11": 44}, "Loading a day twice doubled it. Delete that day before the insert."


def test_other_days_stay(table):
    call(module.replace_day, table, "2020-01-10")
    call(module.replace_day, table, "2020-01-11")
    assert per_day(table) == {"2020-01-10": 39, "2020-01-11": 44}, "Delete only the rows of the day you are loading."


def test_missing_file_deletes_nothing(table):
    table.execute("INSERT INTO raw_payments VALUES ('pay_x', 1, 1, DATE '2020-02-01')")
    with pytest.raises(Exception):
        call(module.replace_day, table, "2020-02-01")
        pytest.fail("There is no file for that day, but replace_day hid the error. Raise it again after ROLLBACK.")
    rows = None
    try:
        rows = per_day(table)
    except Exception:
        pass
    if rows is None:
        pytest.fail("The connection is stuck in a failed transaction. Call ROLLBACK when something fails.")
    assert rows == {"2020-02-01": 1}, "There is no file for that day, but its rows were deleted. Use one transaction."


def test_failed_insert_brings_the_day_back(conn):
    conn.execute("CREATE TABLE raw_payments (payment_id VARCHAR PRIMARY KEY, booking_id BIGINT, amount BIGINT, paid_on DATE)")
    conn.execute("""INSERT INTO raw_payments SELECT payment_id, 1, 1, DATE '2020-02-01'
                    FROM read_json('data/files/payments_2020-01-11.jsonl') LIMIT 1""")  # this id blocks the insert
    conn.execute("INSERT INTO raw_payments VALUES ('pay_old', 1, 1, DATE '2020-01-11')")
    rows = {}
    try:
        call(module.replace_day, conn, "2020-01-11")
    except Exception:
        pass
    try:
        rows = per_day(conn)
    except Exception:
        pass
    assert rows.get("2020-01-11"), "The insert failed and the day is gone. Put DELETE and INSERT in one transaction, with ROLLBACK."
```

**Hints.**

1. The DELETE and the INSERT belong together. If the file is missing, the DELETE must be undone.
2. `read_json(?, format = 'newline_delimited')` takes the path as a parameter, and `CAST(? AS DATE)` turns the day into a date. Put the work in `try`, and `ROLLBACK` in `except`.
3. `INSERT INTO raw_payments (payment_id, booking_id, amount, paid_on) SELECT payment_id, booking_id, amount, CAST(? AS DATE) FROM read_json(?, format = 'newline_delimited')` with `[day, path]`. In `except Exception:` run `conn.execute("ROLLBACK")`, then `raise`.

### `one_transaction` (exercise): Rows and state together

Lesson page: `idempotent_loads`.

**Goal.** Save data and watermark as one unit.

**Scaffold.**

```python file=originals/stage5/one_transaction.py
"""Exercise: save the rows and the watermark together.

If the program stops between the two, the warehouse and the state disagree. One transaction
means both are saved, or neither is.

TASK: write load_batch(conn, rows, watermark).
- Start a transaction with BEGIN.
- upsert_bookings(conn, "bookings", rows), then write_state(conn, "bookings", watermark).
- COMMIT.
- If anything fails: ROLLBACK, then raise the error again.
"""

from source.warehouse import upsert_bookings, write_state


def load_batch(conn, rows: list[dict], watermark: str) -> None:
    # TODO
    raise NotImplementedError
```

**Solution outline.** `BEGIN`, two helper calls, `COMMIT`; `ROLLBACK` and `raise` on error.

```python file=solutions/stage5/one_transaction.py
from source.warehouse import upsert_bookings, write_state


def load_batch(conn, rows: list[dict], watermark: str) -> None:
    conn.execute("BEGIN")
    try:
        upsert_bookings(conn, "bookings", rows)
        write_state(conn, "bookings", watermark)
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
```

**Pass.** Both are saved for two batches; when saving the state fails (a None watermark breaks NOT NULL) the new rows are gone again; when a row fails (`amount` is `n/a`) the watermark has not moved; the error is raised both times and the connection still works. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage5/test_one_transaction.py
import pytest

from source.api import load_day
from source.warehouse import read_state
from checks.conftest import call, load_exercise

module = load_exercise("stage5.one_transaction")
FIRST, SECOND = load_day(1), load_day(2)[500:]


def snapshot(conn):
    try:
        return conn.execute("SELECT count(*) FROM bookings").fetchone()[0], read_state(conn, "bookings")
    except Exception:
        pass
    pytest.fail("The connection is stuck in a failed transaction. Call ROLLBACK when something fails.")


def prepare(conn):
    call(module.load_batch, conn, FIRST, "2020-01-10T23:59:30Z")
    return conn


def test_saves_rows_and_state(conn):
    table = prepare(conn)
    assert snapshot(table) == (500, "2020-01-10T23:59:30Z"), "Both the 500 rows and the watermark should be saved."
    call(module.load_batch, table, SECOND, "2020-01-11T22:20:00Z")
    assert snapshot(table) == (540, "2020-01-11T22:20:00Z"), "A second batch should add 40 rows and move the watermark."


def test_state_fails_so_rows_are_undone(conn):
    table = prepare(conn)
    with pytest.raises(Exception):
        call(module.load_batch, table, SECOND, None)  # cursor_value is NOT NULL
        pytest.fail("Saving the state failed, but load_batch hid the error. Raise it again after ROLLBACK.")
    assert snapshot(table) == (500, "2020-01-10T23:59:30Z"), "Saving the state failed, but the new rows stayed. Put both in one transaction."


def test_rows_fail_so_state_is_undone(conn):
    table = prepare(conn)
    with pytest.raises(Exception):
        call(module.load_batch, table, [{**SECOND[0], "amount": "n/a"}], "2020-01-11T22:20:00Z")
        pytest.fail("The rows failed to load, but load_batch hid the error. Raise it again after ROLLBACK.")
    assert snapshot(table) == (500, "2020-01-10T23:59:30Z"), "The rows failed, but the watermark moved. Those rows would be lost."
```

**Hints.**

1. The two helpers stay as they are. Your work is what goes around them.
2. Use `try` and `except Exception`. COMMIT is the last line of `try`.
3. `conn.execute("BEGIN")`, then in `try`: `upsert_bookings(conn, "bookings", rows)`, `write_state(conn, "bookings", watermark)`, `conn.execute("COMMIT")`. In `except Exception`: `conn.execute("ROLLBACK")` and `raise`.

### `late_and_deleted_rows` (lesson): What the cursor does not see

**Goal.** The learner knows the two blind spots of an incremental load and a fix for each.

**Outline.** (1) Late rows: booking 121 changed at 20:15 on day 2, but its copy of the app was offline, and the API showed it on day 3. Your watermark was already 22:20. (2) Lookback: ask from a few hours before the watermark. Rows come twice, and the merge makes that harmless. Show `strptime`, `timedelta` and `strftime` on another example. (3) How long: look at how late rows really are. Longer costs more rows, never correctness. (4) Deleted rows: a row that is gone has no `updated_at`. Compare the ids. A Python list goes into DuckDB as one parameter: `SELECT unnest(?::BIGINT[])`. (5) Mark, do not delete: `is_deleted` keeps the history. (6) An empty id list means a broken extract, not an empty business. (7) Many teams also do a full load once a week, which repairs everything.

**Diagram.** A time line with the watermark at 22:20 and bookings 121 (20:15) and 122 (20:40) appearing on day 3 behind it. A violet band from 19:20 to 22:20 labelled "lookback, 3 hours".

**Worked example.** Day 3 without a lookback: 46 rows, 121 stays paid. With 3 hours: 56 rows, and 121 is cancelled.

### `lookback_window` (exercise): Look back a little

Lesson page: `late_and_deleted_rows`.

**Goal.** Compute the start of the window.

**Scaffold.**

```python file=originals/stage5/lookback_window.py
"""Exercise: look back a little, to catch late rows.

TASK: write since_with_lookback(watermark, hours).
- watermark is text such as "2020-01-11T22:20:00Z".
- Return the time `hours` earlier, in the same format.
- If watermark is None (the first run), return None.
FORMAT works for both datetime.strptime and strftime.
"""

from datetime import datetime, timedelta

FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def since_with_lookback(watermark: str | None, hours: int = 3) -> str | None:
    # TODO
    raise NotImplementedError
```

**Solution outline.** `strptime`, minus `timedelta`, `strftime`.

```python file=solutions/stage5/lookback_window.py
from datetime import datetime, timedelta

FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def since_with_lookback(watermark: str | None, hours: int = 3) -> str | None:
    if watermark is None:
        return None
    return (datetime.strptime(watermark, FORMAT) - timedelta(hours=hours)).strftime(FORMAT)
```

**Pass.** 22:20 becomes 19:20; two hours before 01:00 on 1 January 2020 is 23:00 on 31 December 2019; None stays None; a fetch on day 3 with the result holds bookings 121 and 122. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage5/test_lookback_window.py
from source.client import fetch_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage5.lookback_window")


def test_goes_back():
    assert call(module.since_with_lookback, "2020-01-11T22:20:00Z") == "2020-01-11T19:20:00Z", "Three hours before 22:20 is 19:20, in the same format."


def test_goes_back_over_midnight():
    assert call(module.since_with_lookback, "2020-01-01T01:00:00Z", hours=2) == "2019-12-31T23:00:00Z", "Use datetime and timedelta so the date changes too."


def test_first_run_has_no_window():
    assert call(module.since_with_lookback, None) is None, "Without a watermark, return None."


def test_catches_the_late_rows(api):
    since = call(module.since_with_lookback, "2020-01-11T22:20:00Z")
    got = {r["id"] for r in fetch_bookings(api(day=3).url, since=since)}
    assert {121, 122} <= got, "Bookings 121 and 122 changed before the watermark but appeared late. The window should catch both."
```

**Hints.**

1. Text cannot be subtracted. Turn it into a datetime, subtract, turn it back.
2. `datetime.strptime(text, FORMAT)` reads it, `timedelta(hours=hours)` is the distance, `.strftime(FORMAT)` writes it.
3. `return (datetime.strptime(watermark, FORMAT) - timedelta(hours=hours)).strftime(FORMAT)`, after `if watermark is None: return None`.

### `mark_deleted` (exercise): Find deleted bookings

Lesson page: `late_and_deleted_rows`.

**Goal.** Compare ids and mark what is gone, with a guard against a broken extract.

**Scaffold.**

```python file=originals/stage5/mark_deleted.py
"""Exercise: find the bookings that were deleted in the source.

A deleted row has no updated_at, so an incremental load never sees it. But the API can list
every id that exists now. An id you have and the source does not was deleted.

TASK: write mark_deleted(conn, source_ids). The table bookings has a column is_deleted BOOLEAN.
- source_ids is a list of ids. If it is empty, the extract is broken:
  raise ValueError and change nothing.
- Set is_deleted to true for every booking whose id is not in source_ids, false for the others.
- Remove no rows.
- Return how many bookings are marked as deleted.
"""


def mark_deleted(conn, source_ids: list[int]) -> int:
    # TODO
    raise NotImplementedError
```

**Solution outline.** Guard, a temp table from the list, one UPDATE, a count.

```python file=solutions/stage5/mark_deleted.py
def mark_deleted(conn, source_ids: list[int]) -> int:
    if not source_ids:
        raise ValueError("The source returned no ids. Refusing to mark every booking as deleted.")
    conn.execute("CREATE OR REPLACE TEMP TABLE source_ids AS SELECT unnest(?::BIGINT[]) AS id", [source_ids])
    conn.execute("UPDATE bookings SET is_deleted = id NOT IN (SELECT id FROM source_ids)")
    return conn.execute("SELECT count(*) FROM bookings WHERE is_deleted").fetchone()[0]
```

**Pass.** 77, 305 and 460 are marked and 3 is returned; all 570 rows stay; a booking that comes back is unmarked; an empty list raises `ValueError` and marks nothing. The second call returns 2. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage5/test_mark_deleted.py
import pytest

from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage5.mark_deleted")
IDS = [r["id"] for r in load_day(3)]


@pytest.fixture
def table(conn):
    create_bookings_table(conn, "bookings")
    insert_bookings(conn, "bookings", load_day(2) + load_day(3)[-30:])
    conn.execute("ALTER TABLE bookings ADD COLUMN is_deleted BOOLEAN DEFAULT false")
    return conn


def deleted(conn):
    return [r[0] for r in conn.execute("SELECT id FROM bookings WHERE is_deleted ORDER BY id").fetchall()]


def test_marks_the_missing_bookings(table):
    n = call(module.mark_deleted, table, IDS)
    assert deleted(table) == [77, 305, 460], f"Marked {deleted(table)[:5]}, expected 77, 305 and 460."
    assert n == 3, "Return how many bookings are marked: 3."


def test_no_row_is_removed(table):
    call(module.mark_deleted, table, IDS)
    assert table.execute("SELECT count(*) FROM bookings").fetchone()[0] == 570, "Keep all 570 rows. Set is_deleted, do not delete."


def test_a_booking_can_come_back(table):
    call(module.mark_deleted, table, IDS)
    n = call(module.mark_deleted, table, IDS + [77])
    assert deleted(table) == [305, 460], "Booking 77 is in the source again, so is_deleted should be false."
    assert n == 2, f"Two bookings are marked now, but you returned {n}. Count the marked rows in the table."


def test_refuses_an_empty_list(table):
    with pytest.raises(ValueError):
        call(module.mark_deleted, table, [])
        pytest.fail("An empty id list means a broken extract. Raise ValueError and change nothing.")
    assert deleted(table) == [], "An empty id list marked bookings as deleted. Check it first."
```

**Hints.**

1. Check for the empty list before anything else.
2. One UPDATE can set true and false at once: `is_deleted = <condition>`. Get the ids into DuckDB with `unnest(?::BIGINT[])`.
3. `UPDATE bookings SET is_deleted = id NOT IN (SELECT unnest(?::BIGINT[]))` with `[source_ids]`, then `SELECT count(*) FROM bookings WHERE is_deleted`.

## Stage 6 — Schema drift

**Quiz topics** (`quiz/stage6.yaml`, one question or more each):

1. Four kinds of drift
2. Which drift stops a load and which passes unseen
3. What old rows hold in a new column
4. Handling a renamed field
5. What a data contract is
6. Evolve compared to freeze
7. What quarantine is for
8. Why a dropped row must be counted

### `schema_drift` (lesson): When the shape changes

**Goal.** The learner can name the kinds of drift and spot them early.

**Outline.** (1) Tuan ships a new app version on day 4 and nobody tells An. (2) Added: `channel`. Your load ignores it and you lose data without an error. (3) Renamed: `nights` is now `night_count`. The old column fills with NULL, and the average stay is wrong. (4) Type change: `amount` arrives as `"2250000"`, which DuckDB converts without a word, or as `"n/a"`, which stops the load. Rows before it stay in the table. (5) Removed. (6) The quiet changes are the dangerous ones. (7) Compare each batch with the shape you expect, and tell someone. (8) `DESCRIBE` lists the columns of a table, and `ALTER TABLE ... ADD COLUMN` adds one: old rows get NULL. (9) A renamed field: keep both raw columns, join them in staging with `coalesce`.

**Diagram.** Booking 570 and booking 571 next to each other as field lists. Lines between equal fields, `nights` to `night_count` in blue, `channel` highlighted.

**Worked example.** Loading day 4's 20 new rows with `insert_bookings`: every `nights` is NULL and `channel` is nowhere, with no error, until a row with `n/a` stops it: `Could not convert string 'n/a' to INT64`.

### `detect_drift` (exercise): Compare a row with the expected shape

Lesson page: `schema_drift`.

**Goal.** Report added, missing and changed fields.

**Scaffold.**

```python file=originals/stage6/detect_drift.py
"""Exercise: compare a row with the shape you expect.

`expected` maps each field to its Python type: {"id": int, "status": str, "nights": int, ...}
`row` is one booking from the API.

TASK: write compare_shape(expected, row). Return a dict with three sorted lists of field names:
- "added":   in the row, but not expected
- "missing": expected, but not in the row
- "changed": in both, but the value has another type. A value of None is not a change.
"""


def compare_shape(expected: dict[str, type], row: dict) -> dict[str, list[str]]:
    # TODO
    raise NotImplementedError
```

**Solution outline.** Set operations on keys, `isinstance` for types.

```python file=solutions/stage6/detect_drift.py
def compare_shape(expected: dict[str, type], row: dict) -> dict[str, list[str]]:
    return {
        "added": sorted(row.keys() - expected.keys()),
        "missing": sorted(expected.keys() - row.keys()),
        "changed": sorted(
            name for name, kind in expected.items()
            if row.get(name) is not None and not isinstance(row[name], kind)
        ),
    }
```

**Pass.** Booking 45 has no drift; 571 has `channel` and `night_count` added and `nights` missing; 575 has `amount` changed; 583 (empty `listing_id`) has nothing changed. **Scaffold fails:** `NotImplementedError`. Catches unsorted lists and treating None as a type change.

**Check.**

```python file=checks/stage6/test_detect_drift.py
from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage6.detect_drift")
ROWS = {r["id"]: r for r in load_day(4)}
EXPECTED = {name: type(value) for name, value in ROWS[44].items()}


def test_no_drift():
    got = call(module.compare_shape, EXPECTED, ROWS[45])
    assert got == {"added": [], "missing": [], "changed": []}, f"Booking 45 has the expected shape, but you returned {got}."


def test_added_and_missing():
    got = call(module.compare_shape, EXPECTED, ROWS[571])
    assert (got or {}).get("added") == ["channel", "night_count"], "Booking 571 has two new fields: channel and night_count, sorted."
    assert got.get("missing") == ["nights"], "Booking 571 no longer has nights."


def test_changed_type():
    got = call(module.compare_shape, EXPECTED, ROWS[575])
    assert (got or {}).get("changed") == ["amount"], "Booking 575 sends amount as text. Only amount changed its type."


def test_empty_value_is_not_a_change():
    got = call(module.compare_shape, EXPECTED, ROWS[583])
    assert (got or {}).get("changed") == [], "listing_id is None in booking 583. An empty value is not a new type."
```

**Hints.**

1. The keys of a dict work like a set: `row.keys() - expected.keys()`.
2. `sorted(...)` turns the set into a list in a fixed order. For types use `isinstance(value, kind)`, and skip values that are None.
3. changed: `sorted(name for name, kind in expected.items() if row.get(name) is not None and not isinstance(row[name], kind))`

### `add_columns` (exercise): Make room for new fields

Lesson page: `schema_drift`.

**Goal.** Evolve a table without losing rows.

**Scaffold.**

```python file=originals/stage6/add_columns.py
"""Exercise: make room for new fields.

TASK: write add_missing_columns(conn, table, row).
`row` holds only plain values (bool, int, float or str). Nested fields are left out.
- Find the fields of `row` that `table` has no column for.
  DESCRIBE <table> returns one row per column. The name comes first.
- Add a column for each one with ALTER TABLE. Pick the type with SQL_TYPES.
- A field name can hold a space, so put double quotes around the column name.
- Return the list of names you added.
"""

SQL_TYPES = {bool: "BOOLEAN", int: "BIGINT", float: "DOUBLE", str: "VARCHAR"}


def add_missing_columns(conn, table: str, row: dict) -> list[str]:
    # TODO
    raise NotImplementedError
```

**Solution outline.** `DESCRIBE`, a loop, `ALTER TABLE ... ADD COLUMN "name" TYPE`.

```python file=solutions/stage6/add_columns.py
SQL_TYPES = {bool: "BOOLEAN", int: "BIGINT", float: "DOUBLE", str: "VARCHAR"}


def add_missing_columns(conn, table: str, row: dict) -> list[str]:
    known = {r[0] for r in conn.execute(f"DESCRIBE {table}").fetchall()}
    added = []
    for name, value in row.items():
        if name not in known:
            conn.execute(f'ALTER TABLE {table} ADD COLUMN "{name}" {SQL_TYPES[type(value)]}')
            added.append(name)
    return added
```

**Pass.** `night_count` BIGINT and `channel` VARCHAR are added and returned; the 500 old rows stay with NULL; a second call returns an empty list; a field named `guest note` works. **Scaffold fails:** `NotImplementedError`. The last case catches a name without quotes.

**Check.**

```python file=checks/stage6/test_add_columns.py
import pytest

from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage6.add_columns")
ROW = {k: v for k, v in load_day(4)[-1].items() if k not in ("contact", "extras")}


@pytest.fixture
def table(conn):
    create_bookings_table(conn, "raw_bookings")
    insert_bookings(conn, "raw_bookings", load_day(1))
    return conn


def types(conn):
    return {r[0]: r[1] for r in conn.execute("DESCRIBE raw_bookings").fetchall()}


def test_adds_the_new_columns(table):
    added = call(module.add_missing_columns, table, "raw_bookings", ROW)
    assert sorted(added or []) == ["channel", "night_count"], f"You returned {added}, expected the two new names."
    got = types(table)
    assert (got.get("night_count"), got.get("channel")) == ("BIGINT", "VARCHAR"), "night_count should be BIGINT and channel VARCHAR."


def test_old_rows_stay(table):
    call(module.add_missing_columns, table, "raw_bookings", ROW)
    n = table.execute("SELECT count(*) FROM raw_bookings WHERE channel IS NULL AND nights IS NOT NULL").fetchone()[0]
    assert n == 500, "The 500 old rows should stay, with NULL in the new columns."


def test_second_run_adds_nothing(table):
    call(module.add_missing_columns, table, "raw_bookings", ROW)
    assert call(module.add_missing_columns, table, "raw_bookings", ROW) == [], "The columns exist now, so return an empty list."


def test_name_with_a_space(table):
    call(module.add_missing_columns, table, "raw_bookings", {**ROW, "guest note": "late arrival"})
    assert "guest note" in types(table), "A field can be called `guest note`. Put the column name in double quotes."
```

**Hints.**

1. First list the columns the table has, then loop over the fields of the row.
2. `{r[0] for r in conn.execute(f"DESCRIBE {table}").fetchall()}` is the set of column names. `type(value)` is the key into `SQL_TYPES`.
3. `conn.execute(f'ALTER TABLE {table} ADD COLUMN "{name}" {SQL_TYPES[type(value)]}')`, then add `name` to the list you return.

### `renamed_column` (exercise): One column from two names

Lesson page: `schema_drift`.

**Goal.** Hide a rename from everyone downstream.

**Scaffold.**

```python file=originals/stage6/renamed_column.py
"""Exercise: one column from two names.

On day 4 the app renamed nights to night_count and added channel. raw_bookings has all of them:
old rows have nights, new rows have night_count and channel. The other one is NULL.
The checker creates the table for you.

TASK: write SQL that creates the view stg_bookings with the columns id, nights, channel.
- nights: the value from whichever column has one.
- channel: 'unknown' for the old rows.
"""

STAGE_BOOKINGS = """
-- your SQL here
"""
```

**Solution outline.** A view with two `coalesce` calls.

```python file=solutions/stage6/renamed_column.py
STAGE_BOOKINGS = """
CREATE OR REPLACE VIEW stg_bookings AS
SELECT
    id,
    coalesce(night_count, nights) AS nights,
    coalesce(channel, 'unknown') AS channel
FROM raw_bookings;
"""
```

**Pass.** Columns are exactly id, nights, channel; `nights` is right for all 587 bookings; 567 have the channel `unknown`. It is a view and not a table. **Scaffold fails:** the SQL is empty.

**Check.**

```python file=checks/stage6/test_renamed_column.py
from source.api import load_day
from checks.conftest import load_exercise, run_sql

module = load_exercise("stage6.renamed_column")
ROWS = load_day(4)


def prepare(conn):
    conn.execute("CREATE TABLE raw_bookings (id BIGINT, nights BIGINT, night_count BIGINT, channel VARCHAR)")
    conn.executemany("INSERT INTO raw_bookings VALUES (?, ?, ?, ?)",
                     [[r["id"], r.get("nights"), r.get("night_count"), r.get("channel")] for r in ROWS])
    run_sql(conn, module, "STAGE_BOOKINGS")
    return conn


def test_columns(conn):
    view = prepare(conn)
    names = [r[0] for r in view.execute("DESCRIBE stg_bookings").fetchall()]
    assert names == ["id", "nights", "channel"], f"stg_bookings has {names}, expected id, nights and channel."


def test_nights_from_both_names(conn):
    view = prepare(conn)
    got = dict(view.execute("SELECT id, nights FROM stg_bookings").fetchall())
    want = {r["id"]: r.get("nights", r.get("night_count")) for r in ROWS}
    wrong = [i for i in want if got.get(i) != want[i]]
    assert not wrong, f"nights is wrong for {len(wrong)} bookings, for example {wrong[:3]}. Use coalesce on both columns."


def test_channel_default(conn):
    view = prepare(conn)
    n = view.execute("SELECT count(*) FROM stg_bookings WHERE channel = 'unknown'").fetchone()[0]
    assert n == 567, f"{n} bookings have the channel 'unknown', expected the 567 from before the change."


def test_it_is_a_view(conn):
    view = prepare(conn)
    n = view.execute("SELECT count(*) FROM duckdb_views() WHERE view_name = 'stg_bookings'").fetchone()[0]
    assert n == 1, "stg_bookings is a table. Use CREATE OR REPLACE VIEW, so it always shows the raw rows of now."
```

**Hints.**

1. In every row one of the two columns has a value and the other is NULL.
2. `coalesce(a, b)` returns the first value that is not NULL.
3. `CREATE OR REPLACE VIEW stg_bookings AS SELECT id, coalesce(night_count, nights) AS nights, coalesce(channel, 'unknown') AS channel FROM raw_bookings`

### `contracts_and_quarantine` (lesson): Decide what may come in

**Goal.** The learner can pick a policy for each kind of change.

**Outline.** (1) A data contract: which fields, which types, which must be filled. (2) Four policies: evolve (accept and add), freeze (stop the load), drop the value, drop the row. (3) Usual choice for raw tables: new columns evolve, type changes stop or go to quarantine. (4) Quarantine: bad rows go to their own place with a reason, good rows load. (5) Repair only what is certain: `"450000"` is a number, `"n/a"` is not. Do not turn it into 0. (6) Count: rows in = good + bad. (7) Someone must look at the quarantine, or it is a bin.

**Diagram.** 20 rows arrive at a gate. 17 go to `bookings`, 3 to `quarantine` with the reasons "amount is not a number" (2) and "listing_id is empty" (1). Highlight the 3.

**Worked example.** Bookings 575 (repaired), 577 (`n/a`) and 583 (no listing), each followed through the gate.

### `quarantine_rows` (exercise): Set bad rows aside

Lesson page: `contracts_and_quarantine`.

**Goal.** Split a batch without dropping anything.

**Scaffold.**

```python file=originals/stage6/quarantine_rows.py
"""Exercise: set bad rows aside, and load the good ones.

On day 4 some bookings arrive with problems: an amount sent as text ("450000"), an amount
that is not a number ("n/a"), and an empty listing_id.

TASK: write split_rows(rows). Return two lists: good, bad.
- A row is bad if listing_id is None, or if amount cannot be turned into an int.
  Add {"row": row, "reason": "..."} to bad. The reason names the field.
- Every other row is good. Its amount must be an int: "450000" becomes 450000.
- Do not change the dicts in `rows`. Build new ones.
"""


def split_rows(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    good, bad = [], []
    # TODO: sort each row into good or bad
    raise NotImplementedError
```

**Solution outline.** One check for None, one `try: int(...)`, a new dict for good rows.

```python file=solutions/stage6/quarantine_rows.py
def split_rows(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    good, bad = [], []
    for row in rows:
        if row["listing_id"] is None:
            bad.append({"row": row, "reason": "listing_id is empty"})
            continue
        try:
            amount = int(row["amount"])
        except (TypeError, ValueError):
            bad.append({"row": row, "reason": f"amount is not a number: {row['amount']!r}"})
            continue
        good.append({**row, "amount": amount})
    return good, bad
```

**Pass.** 20 rows in and 20 out; 577, 583 and 588 are bad; the reasons name `amount` and `listing_id`; every good amount is an int; the input dicts are unchanged. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage6/test_quarantine_rows.py
from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage6.quarantine_rows")
ROWS = load_day(4)[-20:]


def prepare():
    out = call(module.split_rows, ROWS)
    assert isinstance(out, tuple) and len(out) == 2, "Return two lists: good, bad."
    return out


def test_every_row_goes_somewhere():
    result = prepare()
    good, bad = result
    assert len(good) + len(bad) == 20, f"20 rows came in, {len(good)} good and {len(bad)} bad came out. Never drop a row silently."
    assert sorted(b["row"]["id"] for b in bad) == [577, 583, 588], "Bookings 577, 583 and 588 are bad."


def test_reasons():
    result = prepare()
    reasons = {b["row"]["id"]: b.get("reason", "") for b in result[1]}
    assert "amount" in reasons.get(577, "") and "listing_id" in reasons.get(583, ""), "The reason should name the field: amount or listing_id."


def test_good_amounts_are_numbers():
    result = prepare()
    amounts = {r["id"]: r["amount"] for r in result[0]}
    assert all(type(a) is int for a in amounts.values()), "Every good amount should be an int. Booking 575 sends it as text."


def test_input_is_not_changed():
    result = prepare()
    assert isinstance(ROWS[4]["amount"], str), "You changed the input rows. Build a new dict: {**row, \"amount\": amount}."
```

**Hints.**

1. For each row ask two questions, and `continue` after the first problem.
2. `int("450000")` works and `int("n/a")` raises `ValueError`. Use that to decide.
3. `try: amount = int(row["amount"])`, `except (TypeError, ValueError):` add `{"row": row, "reason": "amount is not a number"}` to bad and `continue`. Good rows: `good.append({**row, "amount": amount})`.

## Stage 7 — The same pipeline with dlt

**Quiz topics** (`quiz/stage7.yaml`, one question or more each):

1. What dlt does for you
2. Replace, append and merge
3. What a primary key is for
4. Where dlt keeps its state
5. What `last_value` is on the first run
6. What a child table is
7. What a paginator is
8. What `data_type: freeze` does

### `dlt_basics` (lesson): What dlt takes over

**Goal.** The learner can map the parts built by hand to the parts of dlt.

**Outline.** (1) dlt is a Python library for extract and load. (2) A pipeline has a name, a destination and a dataset (a schema in DuckDB). (3) `pipeline.run(data, table_name=...)`: extract, normalize, load. It finds the types, turns `contact` into `contact__country` and `contact__language`, and puts the list `extras` into its own table `bookings__extras`, linked by `_dlt_parent_id` and `_dlt_id`. (4) `write_disposition`: append (the default), replace, merge with a `primary_key` (without a key, merge appends and says nothing). (5) Its own tables: `_dlt_loads`, `_dlt_pipeline_state`, `_dlt_version`. (6) A table with two columns: "you built" and "dlt has". (7) dlt reports usage to its makers by default. This repo turns that off in `.dlt/config.toml`. (8) Use one database file per pipeline here. Two pipelines that write the same tables in the same dataset can break each other.

**Diagram.** Booking 5 (one extra: motorbike, 150000) as nested JSON on the left. On the right a row in `bookings` and a row in `bookings__extras`, joined by a line. Highlight the two keys.

**Worked example.** Loading day 1: `raw.bookings` 500 rows, `raw.bookings__extras` 420 rows. Show it with `python -m source.warehouse --db work/dlt_first.duckdb "SHOW ALL TABLES"`.

### `first_pipeline` (exercise): Your first pipeline

Lesson page: `dlt_basics`.

**Goal.** Create and run a dlt pipeline.

**Scaffold.**

```python file=originals/stage7/first_pipeline.py
"""Exercise: your first dlt pipeline.

TASK: write load_bookings(rows, db_path, pipelines_dir).
- Create a pipeline with dlt.pipeline:
    pipeline_name "bookings", destination dlt.destinations.duckdb(db_path),
    dataset_name "raw", pipelines_dir pipelines_dir
- Run it on `rows` with table_name "bookings". Every run replaces the table.
- Return what pipeline.run returns.
"""

import dlt


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    from pathlib import Path

    from source.api import load_day

    Path("work").mkdir(exist_ok=True)
    print(load_bookings(load_day(1), "work/dlt_first.duckdb", "work/pipelines"))
```

**Solution outline.** `dlt.pipeline(...)` and `pipeline.run(..., write_disposition="replace")`.

```python file=solutions/stage7/first_pipeline.py
import dlt


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(rows, table_name="bookings", write_disposition="replace")
```

**Pass.** `raw.bookings` has 500 rows; `raw.bookings__extras` has 420 rows that all find their parent; after day 1 and then day 3 there are 567. The pipeline folder is made under `pipelines_dir`. **Scaffold fails:** `NotImplementedError`. The default (append) gives 1067.

**Check.**

```python file=checks/stage7/test_first_pipeline.py
import duckdb

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage7.first_pipeline")


def load(tmp_path, day):
    call(module.load_bookings, load_day(day), str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))
    assert (tmp_path / "pipelines" / "bookings").is_dir(), "Pass pipeline_name=\"bookings\" and pipelines_dir=pipelines_dir to dlt.pipeline."
    return duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True)


def test_loads_the_bookings(tmp_path):
    with load(tmp_path, 1) as conn:
        tables = {r[0] for r in conn.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'raw'").fetchall()}
        assert "bookings" in tables, f"Schema raw has {sorted(tables)}. Use dataset_name=\"raw\" and table_name=\"bookings\"."
        assert conn.execute("SELECT count(*) FROM raw.bookings").fetchone()[0] == 500, "raw.bookings should have 500 rows."


def test_nested_list_gets_its_own_table(tmp_path):
    with load(tmp_path, 1) as conn:
        n = conn.execute("""SELECT count(*) FROM raw.bookings__extras e JOIN raw.bookings b
                            ON e._dlt_parent_id = b._dlt_id""").fetchone()[0]
    assert n == 420, f"raw.bookings__extras has {n} rows with a parent, expected 420. Pass the rows as they are."


def test_second_run_replaces(tmp_path):
    load(tmp_path, 1).close()
    with load(tmp_path, 3) as conn:
        n = conn.execute("SELECT count(*) FROM raw.bookings").fetchone()[0]
    assert n == 567, f"After day 1 and day 3 there are {n} rows, expected 567. Use write_disposition=\"replace\"."
```

**Hints.**

1. Two calls: one creates the pipeline, one runs it.
2. `destination=dlt.destinations.duckdb(db_path)` picks the file. What should a second run do with the table? That is `write_disposition`.
3. `pipeline.run(rows, table_name="bookings", write_disposition="replace")`, on `dlt.pipeline(pipeline_name="bookings", destination=dlt.destinations.duckdb(db_path), dataset_name="raw", pipelines_dir=pipelines_dir)`.

### `dlt_merge` (exercise): Upsert with dlt

Lesson page: `dlt_basics`.

**Goal.** Replace the MERGE statement with two arguments.

**Scaffold.**

```python file=originals/stage7/dlt_merge.py
"""Exercise: upsert with dlt.

This is the merge from stage 5, with two arguments instead of a MERGE statement.

TASK: write load_bookings(rows, db_path, pipelines_dir).
- Create a pipeline like the last one, with pipeline_name "bookings_merge".
- Run it on `rows` with table_name "bookings", so that a known id is updated
  and a new id is inserted.
"""

import dlt


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    # TODO
    raise NotImplementedError
```

**Solution outline.** `write_disposition="merge"`, `primary_key="id"`.

```python file=solutions/stage7/dlt_merge.py
import dlt


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_merge",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(rows, table_name="bookings", write_disposition="merge", primary_key="id")
```

**Pass.** Day 1 and then the 68 rows from day 2 give 540 rows and 401 cancelled; the same rows again still give 540. The pipeline folder is made under `pipelines_dir`. **Scaffold fails:** `NotImplementedError`. Append gives 568, replace gives 68.

**Check.**

```python file=checks/stage7/test_dlt_merge.py
import duckdb

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage7.dlt_merge")
CHANGES = [r for r in load_day(2) if r["updated_at"] >= "2020-01-10T23:59:30Z"]


def load(tmp_path, rows):
    call(module.load_bookings, rows, str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))
    assert (tmp_path / "pipelines" / "bookings_merge").is_dir(), "Pass pipeline_name=\"bookings_merge\" and pipelines_dir=pipelines_dir to dlt.pipeline."
    with duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True) as conn:
        return conn.execute("SELECT id, status FROM raw.bookings").fetchall()


def test_merges_changes(tmp_path):
    load(tmp_path, load_day(1))
    rows = load(tmp_path, CHANGES)
    assert len(rows) == 540, f"After the changes there are {len(rows)} rows, expected 540. Use merge with primary_key=\"id\"."
    assert dict(rows)[401] == "cancelled", "Booking 401 should have its new status."


def test_safe_to_repeat(tmp_path):
    load(tmp_path, load_day(1))
    load(tmp_path, CHANGES)
    assert len(load(tmp_path, CHANGES)) == 540, "Loading the same changes twice should still give 540 rows."
```

**Hints.**

1. Copy the pipeline from the last exercise and change its name. Only the `run` call is different.
2. dlt needs to know what to do (`write_disposition`) and how to recognise a booking (`primary_key`).
3. `pipeline.run(rows, table_name="bookings", write_disposition="merge", primary_key="id")`

### `dlt_cursors` (lesson): dlt remembers the cursor

**Goal.** The learner can use `dlt.sources.incremental` and knows where the state is.

**Outline.** (1) A resource: a function with `@dlt.resource` that yields rows. (2) `updated_at=dlt.sources.incremental("updated_at")` as an argument. `last_value` is None on the first run, or the `initial_value` if you give one. (3) You still have to send it to the API. Without that dlt fetches everything and throws most of it away. (4) Rows on the watermark that dlt has already seen are dropped, so a second run with nothing new loads 0 rows. (5) The state sits in the pipeline folder and in `_dlt_pipeline_state` in the warehouse. If the folder is lost, dlt reads the state back from the warehouse. (6) `lag=10800` is a lookback of 3 hours, in seconds. It also turns off the dropping of rows already seen. (7) `dlt pipeline --pipelines-dir work/pipelines bookings_incremental info -v` (the cursor state shows only with `-v`).

**Diagram.** The loop from stage 4 (read state, fetch, load, save state) with the three steps dlt takes over in violet and "fetch" left to you.

**Worked example.** Day 1, day 2 and day 3: the first requests send no `updated_since`, then `2020-01-10T23:59:30Z`, then `2020-01-11T22:20:00Z`. With `lag=10800` the second is `2020-01-10T20:59:30Z`, the third is `2020-01-11T19:20:00Z`, and booking 121 is cancelled as it should be.

### `dlt_incremental` (exercise): Let dlt remember

Lesson page: `dlt_cursors`.

**Goal.** Write an incremental resource.

**Scaffold.**

```python file=originals/stage7/dlt_incremental.py
"""Exercise: let dlt remember the cursor.

dlt.sources.incremental("updated_at") keeps the largest updated_at of every run.
updated_at.last_value is None on the first run, and the saved value after that.

TASK 1: finish the resource bookings().
- Name it "bookings". Merge on id.
- Yield the bookings that changed since the last run, with fetch_bookings.
TASK 2: write run_pipeline(base_url, db_path, pipelines_dir).
- pipeline_name "bookings_incremental", destination duckdb at db_path, dataset_name "raw".
- Run bookings(base_url).
"""

import dlt

from source.client import fetch_bookings


@dlt.resource(name="bookings")  # TODO: merge on id
def bookings(base_url: str, updated_at=dlt.sources.incremental("updated_at")):
    # TODO: yield the changed rows
    yield []


def run_pipeline(base_url: str, db_path: str, pipelines_dir: str):
    # TODO
    raise NotImplementedError


if __name__ == "__main__":  # run it with the API on --day 1, then again with --day 2
    from pathlib import Path

    Path("work").mkdir(exist_ok=True)
    print(run_pipeline("http://127.0.0.1:8765", "work/dlt_incremental.duckdb", "work/pipelines"))
```

**Solution outline.** `primary_key` and `write_disposition` in the decorator, `since=updated_at.last_value`.

```python file=solutions/stage7/dlt_incremental.py
import dlt

from source.client import fetch_bookings


@dlt.resource(name="bookings", primary_key="id", write_disposition="merge")
def bookings(base_url: str, updated_at=dlt.sources.incremental("updated_at")):
    yield fetch_bookings(base_url, since=updated_at.last_value)


def run_pipeline(base_url: str, db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_incremental",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(bookings(base_url))
```

**Pass.** The first run loads 500; on day 2 the first request sends `updated_since=2020-01-10T23:59:30Z`; the table then has 540 rows, 540 ids and booking 501 once. The pipeline folder is made under `pipelines_dir`. **Scaffold fails:** `run_pipeline` raises `NotImplementedError`. Leaving out `last_value` still gives 540 rows, and fails on the request.

**Check.**

```python file=checks/stage7/test_dlt_incremental.py
import duckdb

from checks.conftest import call, load_exercise

module = load_exercise("stage7.dlt_incremental")


def run(tmp_path, server):
    call(module.run_pipeline, server.url, str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))
    assert (tmp_path / "pipelines" / "bookings_incremental").is_dir(), "Pass pipeline_name=\"bookings_incremental\" and pipelines_dir=pipelines_dir to dlt.pipeline."
    with duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True) as conn:
        return conn.execute("SELECT count(*), count(DISTINCT id), count(*) FILTER (WHERE id = 501) FROM raw.bookings").fetchone()


def test_first_run(api, tmp_path):
    assert run(tmp_path, api())[:2] == (500, 500), "The first run should load all 500 bookings."


def test_second_run_asks_only_for_changes(api, tmp_path):
    server = api()
    run(tmp_path, server)
    before = len(server.requests)
    server.set_day(2)
    total, distinct, tie = run(tmp_path, server)
    since = server.requests[before]["params"].get("updated_since")
    assert since == "2020-01-10T23:59:30Z", f"The second run sent updated_since={since}. Pass updated_at.last_value to fetch_bookings."
    assert (total, distinct, tie) == (540, 540, 1), f"raw.bookings has {total} rows and {distinct} ids, expected 540. Merge on id."
```

**Hints.**

1. The decorator takes the same two arguments as `pipeline.run` did in the last exercise.
2. `fetch_bookings(base_url, since=...)` accepts None, so the first run needs no special case.
3. `@dlt.resource(name="bookings", primary_key="id", write_disposition="merge")`, `yield fetch_bookings(base_url, since=updated_at.last_value)`, and in run_pipeline `return pipeline.run(bookings(base_url))`.

### `dlt_sources_and_contracts` (lesson): Describe the API, control the shape

**Goal.** The learner can read a REST source config and set a schema contract.

**Outline.** (1) `rest_api_source(config)`: `client` (address, auth, paginator) and `resources` (path, params, where the rows are, incremental). (2) What it replaces: your page loop, your retries, your state. dlt's own requests client retries 429 and all 5xx up to 5 tries and obeys `Retry-After`. (3) The cursor paginator: `cursor_path` is where the next cursor is, `cursor_param` is how to send it back. dlt can often guess the paginator and the field with the rows. Write them down anyway: a guess can change when the answer changes. (4) `{incremental.start_value}` in `params`. (5) `schema_contract` for `tables`, `columns` and `data_type`, with evolve, freeze, `discard_row` and `discard_value`. (6) The default is evolve: `"2250000"` is turned into a number without a word, and `"n/a"` lands in a new column `amount__v_text`. (7) After a stopped load the package stays pending, and the next run tries it again and ignores your new data. Clear it with `dlt pipeline --pipelines-dir work/pipelines <name> abort-packages` and answer yes to its question (the error message leaves out `--pipelines-dir`, which is needed here).

**Diagram.** The config as four boxes (auth, paginator, data_selector, incremental), each with an arrow to the part of an API answer or request it describes.

**Worked example.** Booking 577 with the default contract: `amount` is NULL and `amount__v_text` is `n/a`. With `data_type` frozen: `Can't add variant column amount__v_text for table bookings because data_types are frozen`.

### `rest_api_bookings` (exercise): Describe the API to dlt

Lesson page: `dlt_sources_and_contracts`.

**Goal.** Fill in a declarative source.

**Scaffold.**

```python file=originals/stage7/rest_api_bookings.py
"""Exercise: describe the API, and let dlt do the requests.

run_pipeline() is written for you. rest_api_source() reads a dict that describes the API.

TASK: finish bookings_config(base_url, api_key). The parts to fill in:
- auth: a bearer token.
- paginator: type "cursor". The next cursor is in the field next_cursor,
  and you send it back as the parameter cursor.
- data_selector: the field of the answer that holds the rows.
- incremental: the cursor field is updated_at, and the first run starts at
  "2019-01-01T00:00:00Z".
- params: also send updated_since. dlt puts the saved value where you write
  "{incremental.start_value}".
"""

import dlt
from dlt.sources.rest_api import rest_api_source


def bookings_config(base_url: str, api_key: str) -> dict:
    return {
        "client": {
            "base_url": base_url,
            # TODO: "auth": {...},
            # TODO: "paginator": {...},
        },
        "resources": [
            {
                "name": "bookings",
                "primary_key": "id",
                "write_disposition": "merge",
                "endpoint": {
                    "path": "v2/bookings",
                    "params": {"limit": 100},  # TODO: add "updated_since": "{incremental.start_value}"
                    # TODO: "data_selector": ...,
                    # TODO: "incremental": {...},
                },
            }
        ],
    }


def run_pipeline(base_url: str, api_key: str, db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_rest",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(rest_api_source(bookings_config(base_url, api_key)))


if __name__ == "__main__":  # start the API first: python -m source.api
    from pathlib import Path

    Path("work").mkdir(exist_ok=True)
    print(run_pipeline("http://127.0.0.1:8765", "learn-key", "work/dlt_rest.duckdb", "work/pipelines"))
```

**Solution outline.** Five additions to the dict: `auth`, `paginator`, `updated_since`, `data_selector`, `incremental`.

```python file=solutions/stage7/rest_api_bookings.py
import dlt
from dlt.sources.rest_api import rest_api_source


def bookings_config(base_url: str, api_key: str) -> dict:
    return {
        "client": {
            "base_url": base_url,
            "auth": {"type": "bearer", "token": api_key},
            "paginator": {"type": "cursor", "cursor_path": "next_cursor", "cursor_param": "cursor"},
        },
        "resources": [
            {
                "name": "bookings",
                "primary_key": "id",
                "write_disposition": "merge",
                "endpoint": {
                    "path": "v2/bookings",
                    "params": {"limit": 100, "updated_since": "{incremental.start_value}"},
                    "data_selector": "data",
                    "incremental": {"cursor_path": "updated_at", "initial_value": "2019-01-01T00:00:00Z"},
                },
            }
        ],
    }


def run_pipeline(base_url: str, api_key: str, db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_rest",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(rest_api_source(bookings_config(base_url, api_key)))
```

**Pass.** 500 rows from exactly 5 requests with 5 different cursor values; on day 2 the first request sends `updated_since=2020-01-10T23:59:30Z` and the table has 540 rows. **Scaffold fails:** it runs, but without `auth` the API answers 401, and that is the message. dlt would guess `paginator` and `data_selector` correctly for this API, so a separate check looks at the config: `auth`, `paginator` and `data_selector` must be there, in any form.

**Check.**

```python file=checks/stage7/test_rest_api_bookings.py
import duckdb

from source.api import API_KEY
from checks.conftest import call, load_exercise

module = load_exercise("stage7.rest_api_bookings")


def run(tmp_path, server):
    call(module.run_pipeline, server.url, API_KEY, str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))
    with duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True) as conn:
        return conn.execute("SELECT count(*), count(DISTINCT id) FROM raw.bookings").fetchone()


def test_nothing_is_left_to_guess():
    config = call(module.bookings_config, "http://127.0.0.1:1", API_KEY)
    client, endpoint = config["client"], config["resources"][0]["endpoint"]
    empty = [k for k in ("auth", "paginator") if not client.get(k)] + [k for k in ("data_selector",) if not endpoint.get(k)]
    assert not empty, f"Not filled in: {', '.join(empty)}. Write every setting down. dlt guesses only some of them."


def test_loads_every_page(api, tmp_path):
    server = api()
    assert run(tmp_path, server) == (500, 500), "raw.bookings should have 500 rows. Check paginator and data_selector."
    cursors = [r["params"].get("cursor") for r in server.requests]
    assert len(cursors) == 5 and len(set(cursors)) == 5, f"Expected 5 requests with limit=100, got {len(cursors)}."


def test_second_run_is_incremental(api, tmp_path):
    server = api()
    run(tmp_path, server)
    before = len(server.requests)
    server.set_day(2)
    rows = run(tmp_path, server)
    since = server.requests[before]["params"].get("updated_since")
    assert since == "2020-01-10T23:59:30Z", f"The second run sent updated_since={since}. Add the incremental block, and send updated_since in params."
    assert rows == (540, 540), f"After day 2 there are {rows[0]} rows, expected 540."
```

**Hints.**

1. Fill in `auth` first and run it. The API refuses you until the key is there.
2. `"auth": {"type": "bearer", "token": api_key}` and `"data_selector": "data"`. The paginator needs `type`, `cursor_path` (where to read it) and `cursor_param` (how to send it).
3. `"paginator": {"type": "cursor", "cursor_path": "next_cursor", "cursor_param": "cursor"}`, `"incremental": {"cursor_path": "updated_at", "initial_value": "2019-01-01T00:00:00Z"}`, and in params `"updated_since": "{incremental.start_value}"`.

### `dlt_contract` (exercise): Decide what may change

Lesson page: `dlt_sources_and_contracts`.

**Goal.** Allow new columns and stop type changes.

**Scaffold.**

```python file=originals/stage7/dlt_contract.py
"""Exercise: decide what may change.

By default dlt lets everything through: a new field becomes a new column, and an amount of
"n/a" lands in an extra column called amount__v_text. Nobody notices.

TASK: fill in CONTRACT, so that
- new tables and new columns are allowed,
- a value that does not fit the type of its column stops the load.
load_bookings() is written for you.
"""

import dlt

CONTRACT = {"tables": "evolve", "columns": "evolve", "data_type": "evolve"}  # TODO


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_contract",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(
        rows, table_name="bookings", write_disposition="merge", primary_key="id", schema_contract=CONTRACT
    )
```

**Solution outline.** `"data_type": "freeze"`, the other two stay on evolve.

```python file=solutions/stage7/dlt_contract.py
import dlt

CONTRACT = {"tables": "evolve", "columns": "evolve", "data_type": "freeze"}


def load_bookings(rows: list[dict], db_path: str, pipelines_dir: str):
    pipeline = dlt.pipeline(
        pipeline_name="bookings_contract",
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw",
        pipelines_dir=pipelines_dir,
    )
    return pipeline.run(
        rows, table_name="bookings", write_disposition="merge", primary_key="id", schema_contract=CONTRACT
    )
```

**Pass.** Bookings 571 and 575 load, and 571 has `channel = app`; booking 577 (`n/a`) raises `PipelineStepFailed` and no `amount__v_text` column appears. **Scaffold fails:** it runs with everything on evolve, so 577 is loaded and the second test fails. Freezing `columns` as well fails the first.

**Check.**

```python file=checks/stage7/test_dlt_contract.py
import duckdb
import pytest
from dlt.pipeline.exceptions import PipelineStepFailed

from source.api import load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage7.dlt_contract")
NEW = {r["id"]: r for r in load_day(4)[-20:]}


def prepare(tmp_path):
    def run(rows):
        call(module.load_bookings, rows, str(tmp_path / "dlt.duckdb"), str(tmp_path / "pipelines"))

    stopped = False
    try:
        run(load_day(3))
    except PipelineStepFailed:
        stopped = True
    assert not stopped, "The first load was stopped. Set tables to evolve, so dlt may create the table."
    run.query = lambda sql: duckdb.connect(str(tmp_path / "dlt.duckdb"), read_only=True).execute(sql).fetchall()
    return run


def test_new_columns_are_allowed(tmp_path):
    load = prepare(tmp_path)
    stopped = False
    try:
        load([NEW[571], NEW[575]])
    except PipelineStepFailed:
        stopped = True
    assert not stopped, "A new column stopped the load. Set columns to evolve."
    assert load.query("SELECT channel FROM raw.bookings WHERE id = 571") == [("app",)], "Booking 571 should have channel = app."


def test_changed_type_stops_the_load(tmp_path):
    load = prepare(tmp_path)
    with pytest.raises(PipelineStepFailed):
        load([NEW[577]])
        pytest.fail("Booking 577 has the amount n/a, but the load did not stop. Set data_type to freeze.")
    names = {r[0] for r in load.query("SELECT column_name FROM information_schema.columns WHERE table_name = 'bookings'")}
    assert "amount__v_text" not in names, "dlt made an amount__v_text column. Set data_type to freeze."
```

**Hints.**

1. Three settings, and only one of them is wrong.
2. "Stop the load" is called freeze.
3. `CONTRACT = {"tables": "evolve", "columns": "evolve", "data_type": "freeze"}`

## Stage 8 — Run it every day

**Quiz topics** (`quiz/stage8.yaml`, one question or more each):

1. Why a load needs checks
2. What freshness measures
3. Row count compared to the source
4. What a backfill is
5. Half-open windows
6. Exit codes and schedulers
7. The order of the steps in the final pipeline
8. When to use a ready-made tool

### `running_in_production` (lesson): A pipeline that runs without you

**Goal.** The learner knows what a daily pipeline needs besides code that works.

**Outline.** (1) A scheduler (cron, Airflow) starts it. An unhandled exception in Python gives exit code 1, success gives 0. Airflow marks the task from it; cron only mails the output. So never swallow an error. (2) Checks after each load: row count against the source, unique keys, required fields, freshness. `count(*) FILTER (WHERE ...)` counts only some rows, so one query can serve several checks. (3) A good check names what failed. (4) Log one line per run: start, rows fetched, new watermark. (5) Backfill: load an old period again. Cut it into windows, so one failure costs one window. (6) Half-open windows: start included, end not. Windows that touch have no gap and no double rows. (7) Idempotent loads make all of this safe. (8) The final pipeline, in order: read state, look back 3 hours, fetch rows then ids, one transaction (upsert, mark deleted, save watermark), close. A row count check leaves out rows marked deleted.

**Diagram.** A week as seven boxes from a scheduler. Wednesday failed (blue circle). Thursday's run reads the old watermark and picks up both days.

**Worked example.** A backfill of day 1's source in three windows of 4 days from 2019-12-30: 32, 198 and 270 bookings, 500 together.

### `load_checks` (exercise): Check a load

Lesson page: `running_in_production`.

**Goal.** Turn "looks fine" into four named checks.

**Scaffold.**

```python file=originals/stage8/load_checks.py
"""Exercise: check a load before anyone uses it.

TASK: write failed_checks(conn, source_count, now, max_age_hours) for the table bookings.
Return the names of the checks that failed, in this order. An empty list means all is well.
- "row_count":         the table does not have source_count rows
- "unique_id":         an id is there more than once
- "listing_id_filled": a listing_id is NULL
- "fresh":             the newest updated_at is more than max_age_hours before `now`,
                       or there are no rows
"""

from datetime import datetime, timedelta


def failed_checks(conn, source_count: int, now: datetime, max_age_hours: int = 24) -> list[str]:
    # TODO
    raise NotImplementedError
```

**Solution outline.** One SELECT with four aggregates, then four ifs.

```python file=solutions/stage8/load_checks.py
from datetime import datetime, timedelta


def failed_checks(conn, source_count: int, now: datetime, max_age_hours: int = 24) -> list[str]:
    total, ids, empty, newest = conn.execute("""
        SELECT count(*), count(DISTINCT id), count(*) FILTER (WHERE listing_id IS NULL), max(updated_at)
        FROM bookings
    """).fetchone()
    failed = []
    if total != source_count:
        failed.append("row_count")
    if ids != total:
        failed.append("unique_id")
    if empty:
        failed.append("listing_id_filled")
    if newest is None or now - newest > timedelta(hours=max_age_hours):
        failed.append("fresh")
    return failed
```

**Pass.** A good table gives an empty list; each of four broken tables gives exactly its one name (a wrong count, a double booking, an empty `listing_id`, data that is 2 days old); an empty table gives `row_count` and `fresh`. `max_age_hours=72` accepts data that is 2 days old. **Scaffold fails:** `NotImplementedError`. The empty table catches arithmetic with None.

**Check.**

```python file=checks/stage8/test_load_checks.py
from datetime import datetime

import pytest

from source.api import load_day
from source.warehouse import create_bookings_table, insert_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage8.load_checks")
NOW = datetime(2020, 1, 13, 6, 0)


@pytest.fixture
def table(conn):
    create_bookings_table(conn, "bookings")
    insert_bookings(conn, "bookings", load_day(3))
    return conn


def failed(conn, source_count=567, now=NOW, **kwargs):
    return call(module.failed_checks, conn, source_count, now, **kwargs)


def test_good_load(table):
    assert failed(table) == [], "This load is fine. Return an empty list."


def test_row_count(table):
    assert failed(table, source_count=570) == ["row_count"], "The source has 570 rows and the table 567. Return [\"row_count\"]."


def test_duplicates(table):
    insert_bookings(table, "bookings", load_day(3)[:1])
    assert failed(table, source_count=568) == ["unique_id"], "Booking 1 is there twice. Return [\"unique_id\"]."


def test_empty_listing(table):
    table.execute("UPDATE bookings SET listing_id = NULL WHERE id = 5")
    assert failed(table) == ["listing_id_filled"], "Booking 5 has no listing_id. Return [\"listing_id_filled\"]."


def test_old_data(table):
    assert failed(table, now=datetime(2020, 1, 15)) == ["fresh"], "The newest row is 2 days old. Return [\"fresh\"]."
    assert failed(table, now=datetime(2020, 1, 15), max_age_hours=72) == [], "With max_age_hours=72, 2 days is fresh enough. Use the argument."


def test_empty_table(table):
    table.execute("DELETE FROM bookings")
    assert failed(table) == ["row_count", "fresh"], "An empty table fails row_count and fresh, in that order. max() gives None there."
```

**Hints.**

1. One query can deliver all four numbers. The rest is plain Python.
2. `count(*)`, `count(DISTINCT id)`, `count(*) FILTER (WHERE listing_id IS NULL)` and `max(updated_at)`. On an empty table `max` gives None.
3. Freshness: `if newest is None or now - newest > timedelta(hours=max_age_hours): failed.append("fresh")`. Unique: compare `count(DISTINCT id)` with `count(*)`.

### `backfill_windows` (exercise): Cut a backfill into windows

Lesson page: `running_in_production`.

**Goal.** Build windows without gaps or overlaps.

**Scaffold.**

```python file=originals/stage8/backfill_windows.py
"""Exercise: cut a long backfill into windows.

The API returns bookings with updated_since <= updated_at < updated_until. The start is
included and the end is not, so windows that touch have no gap and no overlap.

TASK: write windows(start, end, days). start and end are dates.
- Return a list of (since, until) pairs that cover start up to end, `days` days each.
- The last window stops at end, even if it is shorter.
- Write each border as text: "2020-01-01T00:00:00Z".
"""

from datetime import date, timedelta


def windows(start: date, end: date, days: int) -> list[tuple[str, str]]:
    # TODO
    raise NotImplementedError


if __name__ == "__main__":  # start the API first: python -m source.api
    from source.client import fetch_bookings

    for since, until in windows(date(2019, 12, 30), date(2020, 1, 11), 4):
        print(since, until, len(fetch_bookings("http://127.0.0.1:8765", since, until)), "bookings")
```

**Solution outline.** A loop that moves `start` to the end of the last window, with `min` for the last one.

```python file=solutions/stage8/backfill_windows.py
from datetime import date, timedelta


def windows(start: date, end: date, days: int) -> list[tuple[str, str]]:
    out = []
    while start < end:
        stop = min(start + timedelta(days=days), end)
        out.append((f"{start}T00:00:00Z", f"{stop}T00:00:00Z"))
        start = stop
    return out
```

**Pass.** 6 days in windows of 3 gives two windows that touch; 5 days in windows of 4 ends exactly at `end`; an empty range gives an empty list; fetching all windows of 4 days from 2019-12-30 to 2020-01-11 gives each of the 500 bookings once. **Scaffold fails:** `NotImplementedError`.

**Check.**

```python file=checks/stage8/test_backfill_windows.py
from datetime import date

from source.client import fetch_bookings
from checks.conftest import call, load_exercise

module = load_exercise("stage8.backfill_windows")


def test_splits_the_range():
    got = call(module.windows, date(2020, 1, 1), date(2020, 1, 7), 3)
    want = [("2020-01-01T00:00:00Z", "2020-01-04T00:00:00Z"), ("2020-01-04T00:00:00Z", "2020-01-07T00:00:00Z")]
    assert got == want, f"Got {got}. Each window starts where the one before it ends."


def test_last_window_is_cut():
    got = call(module.windows, date(2020, 1, 1), date(2020, 1, 6), 4)
    assert got and got[-1] == ("2020-01-05T00:00:00Z", "2020-01-06T00:00:00Z"), "The last window must stop at end, not after it."


def test_empty_range():
    assert call(module.windows, date(2020, 1, 1), date(2020, 1, 1), 3) == [], "Nothing between start and end: return an empty list."


def test_every_booking_once(api):
    url = api().url
    ids = [r["id"] for since, until in call(module.windows, date(2019, 12, 30), date(2020, 1, 11), 4)
           for r in fetch_bookings(url, since=since, until=until)]
    assert (len(ids), len(set(ids))) == (500, 500), f"The windows gave {len(ids)} rows and {len(set(ids))} ids, expected 500 of each."
```

**Hints.**

1. The end of one window is the start of the next one.
2. Loop `while start < end`. The window ends at `start + timedelta(days=days)`, or at `end` if that comes first.
3. `stop = min(start + timedelta(days=days), end)`, `out.append((f"{start}T00:00:00Z", f"{stop}T00:00:00Z"))`, `start = stop`.

### `final_pipeline` (exercise): The whole pipeline

Lesson page: `running_in_production`.

**Goal.** Combine state, lookback, retries, upsert, deletes and one transaction.

**Scaffold.**

```python file=originals/stage8/final_pipeline.py
"""Exercise: the whole pipeline.

TASK: write run(base_url, db_path, sleep). It must be safe to run again at any time.
1. Open the warehouse with connect(db_path) and read the state of "bookings".
2. Go back 3 hours from the saved watermark. First run: no watermark, fetch everything.
3. Fetch the changed bookings first, then the list of ids. Pass sleep=sleep to both.
   (The other way round, a booking made in between would look deleted.)
   If the list of ids is empty, the extract is broken: raise ValueError and change no booking.
4. In one transaction:
   - upsert the rows into the table bookings
   - add the column is_deleted if it is missing, and set it: true for every booking
     whose id is not in the list of ids
   - save the largest updated_at as the new watermark
5. Close the connection, also when something fails.
6. Return {"fetched": rows fetched, "total": rows in bookings, "deleted": rows marked deleted}.
"""

import time
from datetime import datetime, timedelta

from source.client import fetch_bookings, fetch_ids
from source.warehouse import connect, read_state, upsert_bookings, write_state

FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def run(base_url: str, db_path: str, sleep=time.sleep) -> dict:
    # TODO
    raise NotImplementedError


if __name__ == "__main__":  # run it with the API on --day 1, 2 and 3. Add --flaky if you like.
    print(run("http://127.0.0.1:8765", "work/final.duckdb"))
```

**Solution outline.** The six steps of the task, about 25 lines with the helpers.

```python file=solutions/stage8/final_pipeline.py
import time
from datetime import datetime, timedelta

from source.client import fetch_bookings, fetch_ids
from source.warehouse import connect, read_state, upsert_bookings, write_state

FORMAT = "%Y-%m-%dT%H:%M:%SZ"
LOOKBACK = timedelta(hours=3)


def run(base_url: str, db_path: str, sleep=time.sleep) -> dict:
    conn = connect(db_path)
    try:
        watermark = read_state(conn, "bookings")
        since = (datetime.strptime(watermark, FORMAT) - LOOKBACK).strftime(FORMAT) if watermark else None
        rows = fetch_bookings(base_url, since=since, sleep=sleep)
        ids = fetch_ids(base_url, sleep=sleep)
        if not ids:
            raise ValueError("The source returned no ids.")
        conn.execute("BEGIN")
        try:
            upsert_bookings(conn, "bookings", rows)
            conn.execute("ALTER TABLE bookings ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT false")
            conn.execute("UPDATE bookings SET is_deleted = NOT list_contains(?::BIGINT[], id)", [ids])
            if rows:
                write_state(conn, "bookings", max(row["updated_at"] for row in rows))
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        total, deleted = conn.execute("SELECT count(*), count(*) FILTER (WHERE is_deleted) FROM bookings").fetchone()
        return {"fetched": len(rows), "total": total, "deleted": deleted}
    finally:
        conn.close()
```

**Pass.** The checker runs days 1, 2 and 3 against an API that fails twice. Totals are 500, 540 and 570 and day 3 reports 3 deleted; the two failures caused waits of 1 and 2 seconds through `sleep`; the rows that are not deleted equal the source on day 3, including the late bookings 121 and 122; the second run sends `updated_since` and fetches fewer than 100 rows; running day 3 again changes nothing. The ids are fetched last. When saving the watermark fails, the rows of that run are gone again and the database is closed. When the API sends an empty id list, `run` raises `ValueError` and the table stays as it was. **Scaffold fails:** `NotImplementedError`. A lookback of 2 hours misses 121.

**Check.**

```python file=checks/stage8/test_final_pipeline.py
import duckdb
import pytest

from source import warehouse
from source.api import Handler, load_day
from checks.conftest import call, load_exercise

module = load_exercise("stage8.final_pipeline")


@pytest.fixture
def pipeline(api, tmp_path):
    server = api(faults={2: (503, {}), 9: (429, {"Retry-After": "2"})})
    db, slept = str(tmp_path / "final.duckdb"), []

    def run(day):
        server.set_day(day)
        return call(module.run, server.url, db, sleep=slept.append)

    def query(sql):
        with duckdb.connect(db, read_only=True) as conn:
            return conn.execute(sql).fetchall()

    run.query, run.server, run.slept = query, server, slept
    return run


def test_three_days(pipeline):
    got = [pipeline(day) for day in (1, 2, 3)]
    assert [g["total"] for g in got if g] == [500, 540, 570], f"Your totals: {[g and g.get('total') for g in got]}, expected 500, 540, 570."
    assert pipeline.slept == [1, 2], f"The API failed twice, but sleep was called with {pipeline.slept}. Pass sleep=sleep to the fetch helpers."
    assert got[2]["deleted"] == 3, "Three bookings are gone on day 3. Mark them with is_deleted."


def test_warehouse_matches_the_source(pipeline):
    for day in (1, 2, 3):
        pipeline(day)
    got = dict(pipeline.query("SELECT id, status FROM bookings WHERE NOT is_deleted"))
    want = {r["id"]: r["status"] for r in load_day(3)}
    wrong = sorted(i for i in want.keys() | got.keys() if want.get(i) != got.get(i))
    assert not wrong, f"These bookings differ from the source: {wrong[:5]}. 121 and 122 came late (look back 3 hours). 77, 305 and 460 were deleted (mark them)."


def test_only_changes_are_fetched(pipeline):
    pipeline(1)
    before = len(pipeline.server.requests)
    second = pipeline(2)
    asked = [r["params"] for r in pipeline.server.requests[before:] if r["path"] == "/v2/bookings"]
    assert asked and asked[0].get("updated_since"), "The second run asked for everything. Read the saved watermark."
    assert second["fetched"] < 100, f"The second run fetched {second['fetched']} rows. Only changes and the lookback should come."


def test_bookings_before_ids(pipeline):
    pipeline(1)
    paths = [r["path"] for r in pipeline.server.requests]
    assert paths[-1] == "/v2/bookings/ids", "Fetch the bookings first and the list of ids last."


def test_failed_run_saves_nothing(pipeline, monkeypatch):
    pipeline(1)

    used = []

    def broken(*args, **kwargs):
        used.append(1)
        raise RuntimeError("simulated failure")

    monkeypatch.setattr(warehouse, "write_state", broken)
    monkeypatch.setattr(module, "write_state", broken, raising=False)
    error = None
    try:
        pipeline(2)
    except RuntimeError as e:
        error = e  # keeps the frame of run(), so a connection left open stays open
    if not used:
        return  # the watermark is saved with other SQL: nothing to break here
    assert error is not None, "Saving the watermark failed, but run() returned normally. Raise the error again after ROLLBACK."
    rows = None
    try:
        rows = pipeline.query("SELECT count(*) FROM bookings")[0][0]
    except duckdb.Error:
        pass
    assert rows is not None, "The database is still open after a failed run. Close the connection in finally."
    assert rows == 500, "Saving the watermark failed, but the new rows stayed. Put both in one transaction."


def test_refuses_an_empty_id_list(pipeline, monkeypatch):
    pipeline(1)
    real = Handler.route

    def no_ids(self, path, params):
        return (200, {"ids": []}) if path == "/v2/bookings/ids" else real(self, path, params)

    monkeypatch.setattr(Handler, "route", no_ids)
    refused = False
    try:
        pipeline(2)
    except ValueError:
        refused = True
    assert refused, "An empty id list means a broken extract. Raise ValueError before you change the table."
    rows = pipeline.query("SELECT count(*), count(*) FILTER (WHERE is_deleted) FROM bookings")[0]
    assert rows == (500, 0), "The id list was empty, but the table changed. Check the list before the transaction."


def test_running_a_day_twice(pipeline):
    for day in (1, 2, 3):
        pipeline(day)
    once = pipeline.query("SELECT id, status, updated_at, is_deleted FROM bookings ORDER BY id")
    pipeline(3)
    assert pipeline.query("SELECT id, status, updated_at, is_deleted FROM bookings ORDER BY id") == once, "Running day 3 again changed the table."
```

**Hints.**

1. Build it in the order of the task, bookings before ids, and run it by hand with the API on day 1. Every part is an exercise you have done, and the helpers cover most of it.
2. `since` is None on the first run, else the watermark minus `timedelta(hours=3)`. Raise `ValueError` if the list of ids is empty. `ALTER TABLE bookings ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT false` is safe to repeat. Use `try/finally` to close the connection.
3. Inside the transaction: `upsert_bookings(conn, "bookings", rows)`, the ALTER, `UPDATE bookings SET is_deleted = NOT list_contains(?::BIGINT[], id)` with `[ids]`, `if rows: write_state(conn, "bookings", max(r["updated_at"] for r in rows))`, then COMMIT. On error: ROLLBACK and `raise`.

### `choosing_a_tool` (lesson): Write it, or use a tool

**Goal.** The learner can argue for a hand-written script, dlt, or a hosted connector, and knows where to go next.

**Outline.** (1) Four options: your own script, a library (dlt), a platform you host, with connectors (Airbyte, licence ELv2), a paid service (Fivetran). (2) Questions that decide: is there a connector, how many sources, who repairs it at night, what does it cost, how odd is the API. (3) What stays your job with every tool: keys, cursor field, deletes, drift policy, checks. (4) What to say in an interview: the seven words cursor, watermark, state, idempotent, late data, schema drift, backfill, each with the booking that shows it. (5) An extra: run your final pipeline on `--day 4`, see it stop on `n/a`, add your quarantine from stage 6, and fill `nights` from `night_count` (without that, 17 rows get NULL `nights` and no error). (6) Next course: data modeling, which starts from the raw tables you can now build.

**Diagram.** A scale from "more control, more work" to "less work, more cost" with the four options on it. No logos: write the names by hand.

**Worked example.** Three short cases with a choice and a reason: one partner sheet per month; the booking API of this course; twelve well-known SaaS tools and one analyst.
