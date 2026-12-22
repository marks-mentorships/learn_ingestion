import requests


def fetch_page(base_url: str, page: int = 1, per_page: int = 50) -> list[dict]:
    response = requests.get(f"{base_url}/bookings", params={"page": page, "per_page": per_page}, timeout=10)
    response.raise_for_status()
    return response.json()["data"]
