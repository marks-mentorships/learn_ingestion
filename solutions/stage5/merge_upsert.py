MERGE_BOOKINGS = """
MERGE INTO bookings AS t
USING new_bookings AS s
ON t.id = s.id
WHEN MATCHED AND s.updated_at >= t.updated_at THEN
    UPDATE SET status = s.status, amount = s.amount, updated_at = s.updated_at
WHEN NOT MATCHED THEN
    INSERT (id, status, amount, updated_at) VALUES (s.id, s.status, s.amount, s.updated_at);
"""
