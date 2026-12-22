from datetime import datetime, timedelta

FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def since_with_lookback(watermark: str | None, hours: int = 3) -> str | None:
    if watermark is None:
        return None
    return (datetime.strptime(watermark, FORMAT) - timedelta(hours=hours)).strftime(FORMAT)
