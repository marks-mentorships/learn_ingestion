## Hint 1

Copy the pipeline from the last exercise and change its name. Only the `run` call is different.

## Hint 2

dlt needs to know what to do (`write_disposition`) and how to recognise a booking (`primary_key`).

## Hint 3

```python
return pipeline.run(rows, table_name="bookings", write_disposition="merge", primary_key="id")
```
