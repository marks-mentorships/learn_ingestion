def split_rows(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    good, bad = [], []
    for row in rows:
        if row["listing_id"] is None:
            bad.append({"row": row, "reason": "listing_id is empty"})
            continue
        try:
            amount = int(row["amount"])
        except (TypeError, ValueError):
            bad.append({"row": row, "reason": f"amount is not a number: {row['amount']!r}"})
            continue
        good.append({**row, "amount": amount})
    return good, bad
