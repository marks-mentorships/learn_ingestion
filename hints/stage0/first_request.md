## Hint 1

Start the API in its own terminal with `python -m source.api`. It must keep running while you use curl in another one.

## Hint 2

`/health` answers with `status` and `bookings`. The page answer ends with `total` and `total_pages`. The last command prints only the status code.

## Hint 3

The status is the text `"ok"`. With 500 bookings and 50 per page there are 500 / 50 pages. A path that needs a key answers 401 when you send none.

```python
API_STATUS = "ok"
BOOKING_COUNT = 500
TOTAL_PAGES = 500 // 50
STATUS_WITHOUT_KEY = 401
```
