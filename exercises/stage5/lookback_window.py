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
