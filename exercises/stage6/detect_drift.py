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
