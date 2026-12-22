## Hint 1

The decorator takes the same two arguments as `pipeline.run` did in the last exercise.

## Hint 2

`fetch_bookings(base_url, since=...)` accepts `None`, so the first run needs no special case.

## Hint 3

```python
@dlt.resource(name="bookings", primary_key="id", write_disposition="merge")
# inside bookings():
yield fetch_bookings(base_url, since=updated_at.last_value)
# at the end of run_pipeline(), after creating the pipeline:
return pipeline.run(bookings(base_url))
```
