from datetime import date, timedelta


def windows(start: date, end: date, days: int) -> list[tuple[str, str]]:
    out = []
    while start < end:
        stop = min(start + timedelta(days=days), end)
        out.append((f"{start}T00:00:00Z", f"{stop}T00:00:00Z"))
        start = stop
    return out
