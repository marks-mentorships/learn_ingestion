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
