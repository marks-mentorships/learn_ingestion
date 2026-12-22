def wait_seconds(attempt: int, retry_after: str | None = None, base: float = 1.0, cap: float = 30.0) -> float:
    if retry_after is not None:
        return float(retry_after)
    return min(base * 2 ** (attempt - 1), cap)
