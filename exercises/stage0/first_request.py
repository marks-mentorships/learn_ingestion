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
