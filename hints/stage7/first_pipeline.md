## Hint 1

Two calls: one creates the pipeline, one runs it.

## Hint 2

`destination=dlt.destinations.duckdb(db_path)` picks the file. What should a second run do with the table? That is `write_disposition`.

## Hint 3

```python
pipeline = dlt.pipeline(
    pipeline_name="bookings",
    destination=dlt.destinations.duckdb(db_path),
    dataset_name="raw",
    pipelines_dir=pipelines_dir,
)
return pipeline.run(rows, table_name="bookings", write_disposition="replace")
```
