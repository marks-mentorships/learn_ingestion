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
