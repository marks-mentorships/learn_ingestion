SQL_TYPES = {bool: "BOOLEAN", int: "BIGINT", float: "DOUBLE", str: "VARCHAR"}


def add_missing_columns(conn, table: str, row: dict) -> list[str]:
    known = {r[0] for r in conn.execute(f"DESCRIBE {table}").fetchall()}
    added = []
    for name, value in row.items():
        if name not in known:
            conn.execute(f'ALTER TABLE {table} ADD COLUMN "{name}" {SQL_TYPES[type(value)]}')
            added.append(name)
    return added
