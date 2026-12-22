def new_watermark(rows: list[dict], previous: str | None) -> str | None:
    newest = max((row["updated_at"] for row in rows), default=None)
    if newest is None:
        return previous
    if previous is None:
        return newest
    return max(newest, previous)
