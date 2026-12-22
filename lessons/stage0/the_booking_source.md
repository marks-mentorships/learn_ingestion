# The booking API and its four days

Tuan gives An an **API**: a way for one program to ask another for data. You send an HTTP request and get JSON back. In this course the API is a small program in the repo. It runs on your computer and needs no internet.

## Three terminals

Use three terminal tabs:

1. **The course**: `ingestion-learn` runs here.
2. **The API**: it keeps running.
3. **Your commands**: `curl`, `python` and queries.

**Mac:** **Cmd + T** opens a new tab.

**WSL:** **Ctrl + Shift + D** in Windows Terminal duplicates the current Ubuntu tab.

In each new tab, run:

```bash
cd ~/learn_ingestion
source .venv/bin/activate
```

![Three terminal windows: the course, the API started with python -m source.api, and your commands. An HTTP request goes from the third window to the API, and SQL goes from it to the file work/warehouse.duckdb.](../../images/stage0/the_booking_source/01_three_terminals.png)

## Start it and ask

In tab 2:

```bash
python -m source.api
```

```text
Booking API, day 1: http://127.0.0.1:8765  (Ctrl + C stops it)
```

In tab 3, ask whether it is up. `curl` sends a request and prints the answer. `-s` hides the progress bar.

```bash
curl -s http://127.0.0.1:8765/health
```

```json
{"status": "ok", "day": 1, "bookings": 500}
```

## The four paths

| Path | Answer |
| --- | --- |
| `/health` | the status, the day and the number of bookings |
| `/bookings` | bookings by page number, newest first |
| `/v2/bookings` | bookings by page cursor, oldest change first. Needs a key |
| `/v2/bookings/ids` | every id that exists now. Needs a key |

## Read an answer

Ask for one booking per page:

```bash
curl -s "http://127.0.0.1:8765/bookings?page=1&per_page=1"
```

The answer is one long line. It is wrapped here to fit the page.

```json
{"data": [{"id": 500, "user_id": 8, "listing_id": 7, "status": "paid", "nights": 3,
 "amount": 1830000, "contact": {"country": "VN", "language": "vi"},
 "extras": [{"code": "motorbike", "price": 150000}],
 "created_at": "2020-01-10T17:30:00Z", "updated_at": "2020-01-10T23:59:30Z"}],
 "page": 1, "per_page": 1, "total": 500, "total_pages": 500}
```

- `data` is the list of bookings on this page.
- `page` and `per_page` repeat what you asked for. A page holds at most 100 bookings.
- `total` is the number of bookings in the source.
- `total_pages` is how many pages you need at this page size.

Keep the quotes around the address. Without them, the shell reads `?` and `&` as its own signs.

## The key

The `/v2` paths need an **API key**, a secret text that tells the API who is asking. You send it in a header. The key of this practice API is `learn-key`.

```bash
curl -s -H "Authorization: Bearer learn-key" "http://127.0.0.1:8765/v2/bookings?limit=1"
```

```json
{"data": [{"id": 1, "user_id": 7, "listing_id": 5, "status": "paid", "nights": 3,
 "amount": 3180000, "contact": {"country": "US", "language": "en"},
 "extras": [{"code": "breakfast", "price": 80000}, {"code": "airport_pickup", "price": 250000}, {"code": "motorbike", "price": 150000}],
 "created_at": "2019-12-30T00:30:00Z", "updated_at": "2019-12-30T00:30:00Z"}],
 "next_cursor": "MjAxOS0xMi0zMFQwMDozMDowMFp8MQ=="}
```

Without the right key, the API answers with the **status code** 401. A status code is the number that says how a request went. 200 is success. 401 means no valid key.

To see only the status code of a request, add two options:

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8765/health
```

```text
200
```

- `-o /dev/null` throws the answer away.
- `-w "%{http_code}\n"` prints the status code.

`next_cursor` is the **page cursor**: you send it back to get the next page. Stage 2 uses it.

## Days

The source changes over time, like a real one. You choose the day when you start the API. Stop it with **Ctrl + C**, then start it again:

```bash
python -m source.api --day 2
```

This is the same source one day later.

| Day | Date | Bookings |
| --- | --- | --- |
| 1 (default) | 2020-01-10 | 500 |
| 2 | 2020-01-11 | 540 |
| 3 | 2020-01-12 | 567 |
| 4 | 2020-01-13 | 587 |

New bookings arrive and some rows change. Not sure which day is running? Ask `/health`. The exercises in this stage use day 1.

## The files

An's other two sources are files in `data/files`:

- `listings.csv`: 12 listings, typed by hand
- `payments_2020-01-10.jsonl`, `payments_2020-01-11.jsonl` and `payments_2020-01-12.jsonl`: one payment per line

Stage 1 loads them.

## Your warehouse

Your warehouse is one file, `work/warehouse.duckdb`. Query it with:

```bash
python -m source.warehouse "SHOW TABLES"
```

Before your first load, the file does not exist. The command says so and uses an empty database:

```text
/Users/an/learn_ingestion/work/warehouse.duckdb does not exist yet, so this runs on an empty database.
┌─────────┐
│  name   │
│ varchar │
└─────────┘
  0 rows 
```

The start of the path is your own home folder.

DuckDB allows one writing program at a time. A second program that opens the file fails with `Could not set lock on file`. Close the first one, then run the command again.

The checks start their own API and use their own database. Nothing you do in `work/` can break them.

## Common mistakes

- Running `curl` in the tab where the API runs. That tab is busy. Use another one.
- Starting the API twice. The second one stops with `Could not use port 8765: ... Stop the other program or pass --port 8766.`
- Seeing `curl` print nothing. With `-s` it is silent when nothing answers. Check that the API is still running. With `-w "%{http_code}\n"` it prints `000`, which is not a status code.
- Leaving the API on day 2 and wondering why the counts differ. Restart it without `--day`.

Press `n` and do the exercise.
