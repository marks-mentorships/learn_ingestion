## Hint 1

`fetchone()` returns `None` when there is no row. Check that before you take `[0]`.

## Hint 2

A plain `INSERT` fails on the second write, because `stream` is the primary key. DuckDB has `INSERT OR REPLACE`.

## Hint 3

```python
conn.execute("SELECT cursor_value FROM _ingest_state WHERE stream = ?", [stream])
conn.execute("INSERT OR REPLACE INTO _ingest_state VALUES (?, ?)", [stream, cursor_value])
```
