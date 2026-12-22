import requests


def iter_bookings(base_url: str, api_key: str, limit: int = 100):
    params = {"limit": limit}
    headers = {"Authorization": f"Bearer {api_key}"}
    while True:
        response = requests.get(f"{base_url}/v2/bookings", params=params, headers=headers, timeout=10)
        response.raise_for_status()
        body = response.json()
        yield from body["data"]
        if body["next_cursor"] is None:
            return
        params["cursor"] = body["next_cursor"]
