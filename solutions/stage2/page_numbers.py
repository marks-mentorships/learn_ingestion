import requests


def fetch_all(base_url: str, per_page: int = 50) -> list[dict]:
    rows = []
    page = 1
    while True:
        response = requests.get(f"{base_url}/bookings", params={"page": page, "per_page": per_page}, timeout=10)
        response.raise_for_status()
        body = response.json()
        rows += body["data"]
        if page >= body["total_pages"]:
            return rows
        page += 1
