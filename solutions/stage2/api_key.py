import os

import requests


def auth_headers() -> dict:
    key = os.environ.get("BOOKINGS_API_KEY")
    if not key:
        raise RuntimeError("Set BOOKINGS_API_KEY before you run this.")
    return {"Authorization": f"Bearer {key}"}


def count_bookings(base_url: str) -> int:
    response = requests.get(f"{base_url}/v2/bookings/ids", headers=auth_headers(), timeout=10)
    response.raise_for_status()
    return len(response.json()["ids"])
