## Hint 1

Fill in `auth` first and run it. The API refuses you until the key is there.

## Hint 2

Use `"auth": {"type": "bearer", "token": api_key}` and `"data_selector": "data"`. The paginator needs `type`, `cursor_path` (where to read it) and `cursor_param` (how to send it).

## Hint 3

```python
# in "client":
"paginator": {"type": "cursor", "cursor_path": "next_cursor", "cursor_param": "cursor"},
# in "endpoint":
"params": {"limit": 100, "updated_since": "{incremental.start_value}"},
"incremental": {"cursor_path": "updated_at", "initial_value": "2019-01-01T00:00:00Z"},
```
