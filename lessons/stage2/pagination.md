# Getting all the pages

The API has 500 bookings, but one request gives you at most 100. APIs send **pages** so that no single answer gets too big or too slow. A `per_page` of 500 is quietly cut to 100 here. Your code has to ask again and again until nothing is left.

## Page numbers

```bash
curl -s "http://127.0.0.1:8765/bookings?page=2&per_page=50"
```

The answer holds `data`, `page`, `per_page`, `total` and `total_pages`. With 500 bookings and 50 per page, `total_pages` is 10. You ask for page 1, then 2, and stop after page 10. This API lists the newest booking first.

## Where page numbers go wrong

A page number means "skip this many rows". The source can change between two of your requests.

![Top: page 1 holds bookings 500 down to 451. Booking 501 arrives, so page 2 starts with 451 again. Bottom: with a cursor, page 1 ends at booking 51, next_cursor means after booking 51, and page 2 starts at 52.](../../images/stage2/pagination/01_shift_and_cursor.png)

- **A row is added** at the front. Every row moves back one place. The last row of page 1 comes again as the first row of page 2.
- **A row is deleted** from a page you already read. Every later row moves forward one place. One row slides onto the page you finished, and you never see it.

No error appears in either case.

## Cursors

A **page cursor** is a bookmark that means "give me what comes after this row". New rows cannot shift it.

```bash
curl -s -H "Authorization: Bearer learn-key" "http://127.0.0.1:8765/v2/bookings?limit=1"
```

```text
{"data": [{"id": 1, ...}], "next_cursor": "MjAxOS0xMi0zMFQwMDozMDowMFp8MQ=="}
```

(The booking is shortened here.) Send the text back as `cursor=...`, unchanged, to get the next page. Do not build it or edit it. A cursor the API cannot read gives 400. On the last page, `next_cursor` is `null`, which Python reads as `None`.

This path lists the oldest change first, by `updated_at`. So the ids are not always in order: the first page of 50 ends with 49 and then 51. A booking that changes while you read moves to the end of the list, so you may get it twice.

The course also ships a finished client in `source/client.py`. It has a cursor loop, so it shows one answer to `cursor_pages`. It is there so later stages work even if you skip an exercise. Try your own first.

## Yield rows one page at a time

A **generator** is a function with `yield`. It hands out one value, pauses, and goes on when you ask for the next. `yield from a_list` hands out every item of the list, one by one.

```python
def numbers():
    for start in (1, 4, 7):
        print("fetching", start)
        yield from [start, start + 1, start + 2]

for n in numbers():
    print(n)
    if n == 4:
        break
```

```text
fetching 1
1
2
3
fetching 4
4
```

The third "page" was never fetched. A pipeline built this way holds one page in memory, not the whole source.

## Know when to stop

Every page loop needs a way out:

- Page numbers: stop after page `total_pages`.
- Cursors: stop when `next_cursor` is `None`.

Stopping at the first page that is not full also works. Here it costs one extra request: 500 divides evenly by 50, so page 10 is full and only page 11 comes back empty.

In an **endless loop**, the same request goes out again and again and the program never ends. The usual cause is that you forgot to move on: `page` never grows, or the new cursor is never sent. `Ctrl + C` stops it.

## Save before you load

A later step may fail. Keep what you fetched in a file first. **JSON Lines** is one JSON object per line. `json.dumps(row)` makes the line, and you add `"\n"`.

The API can fail in the middle. Then a half-written file looks like a complete one. So write under a temporary name and rename at the end.

```python
import json
import os
from pathlib import Path

path = Path("work/demo/listings.jsonl")
path.parent.mkdir(parents=True, exist_ok=True)     # make the folder
tmp = path.with_name(path.name + ".tmp")           # work/demo/listings.jsonl.tmp
with open(tmp, "w", encoding="utf-8") as f:
    f.write(json.dumps({"listing_id": 2}) + "\n")
os.replace(tmp, path)                              # rename in one step
```

`os.replace` swaps the whole file in one step. The temporary file sits in the same folder, so this is a rename and not a copy. If the code stops before that line, the old file is untouched. The `.tmp` file stays behind, and the next run writes over it.

## Try a busy source

Do this after the `page_numbers` exercise. Stop the API with `Ctrl + C` and start it with `--busy`. A new booking now arrives after each `/bookings` page.

```bash
python -m source.api --busy
```

In another tab, run your exercise:

```bash
python -m exercises.stage2.page_numbers
```

```text
510 rows, 500 different bookings
```

There are 10 extra rows, and they are all repeats. The bookings that arrived during the run are not in your result. Run it again without restarting the API and the numbers grow: `521 rows, 511 different bookings`.

`--busy` changes only `/bookings`, so it does not test cursors.

## Common mistakes

- Returning inside the loop before the last page, so you keep only page 1.
- Changing the page cursor before sending it back.
- Building a full list in a function that should `yield`.
- Writing straight to the final file.

Press `n` and do the exercise.
