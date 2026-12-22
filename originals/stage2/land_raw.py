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
