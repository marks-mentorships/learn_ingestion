# Glossary

Words used in this course. The words every course shares (stage, item, lesson, exercise) are in the [engine glossary](https://github.com/marks-mentorships/learn_engine/blob/main/GLOSSARY.md).

## Moving data

**Ingestion**: Getting data out of its source and into the warehouse. It is the extract and load steps together.

**Source**: The system the data comes from. Here: the booking API, the listings sheet and the payment files.

**Extract**: Get a copy of the data out of the source.

**Load**: Put the copy into the warehouse.

**Transform**: Change data into the shape people need, such as real types and one row per booking.

**ETL and ELT**: The order of the steps. ETL transforms before the load. ELT loads first and transforms inside the warehouse, so a mistake can be redone from the raw copy.

**Pipeline**: The program that runs these steps in order, usually every day.

**Warehouse**: The database for questions about the business, separate from the database the app runs on. Here it is a DuckDB file.

**Raw table**: A table with the data as the source sent it, changed as little as possible. Names start with `raw_`.

**Staging table**: A table made from a raw table, with clean names and types. Names start with `stg_`.

## Files and APIs

**CSV**: A text file with one row per line and a separator between values. It holds no types: every value is text.

**JSON Lines**: A text file with one JSON object per line. The file ending is `.jsonl`.

**API**: A way for one program to ask another for data. Here you send HTTP requests and get JSON back.

**Status code**: The number in an HTTP answer that says how it went. 200 is success, 401 means no valid key, 429 means too many requests, and 5xx means the server failed.

**API key**: A secret text that tells the API who is asking. Keep it in an environment variable, not in the code.

**Pagination**: Sending a long list in parts, called pages.

**Page cursor**: The value an API gives you to ask for the next page, here `next_cursor`. It is not the pipeline's cursor field.

**Rate limit**: The number of requests an API accepts in a period. Above it, the API answers 429.

**Timeout**: The longest time your code waits for an answer before it gives up.

**Retry**: Sending the same request again after a failure that may pass, such as 503.

**Backoff**: Waiting longer after each failed try. **Exponential backoff** doubles the wait each time.

**Retry-After**: A header in the answer that says how many seconds to wait before the next try.

## Repeated loads

**Full load**: Fetch everything and replace the table.

**Incremental load**: Fetch only the rows that changed since the last run.

**Cursor field**: The column that shows what changed, here `updated_at`.

**Watermark**: The largest cursor field value loaded so far. The next run starts there.

**State**: What the pipeline saves between runs. Here it is the watermark, in the table `_ingest_state`.

**Idempotent**: Running it twice gives the same result as running it once.

**Key**: The column, or columns, that identify one row. For a booking it is `id`.

**Upsert**: Update the row if its key exists, and insert it if not. **Merge** is the SQL statement that can do this.

**Transaction**: A group of statements that succeed or fail together. Half of the work is never saved.

**Late row**: A row that reaches the source after newer rows were loaded, so its `updated_at` is behind the watermark.

**Lookback**: Starting the next extract some hours before the watermark, to catch late rows.

**Hard delete**: A row that is removed from the source. It leaves no `updated_at` behind, so an incremental load does not see it.

**Soft delete**: Marking a row as deleted, here with `is_deleted`, and keeping it.

**Backfill**: Loading an old period again, or for the first time.

**Half-open window**: A period that includes its start and not its end. Windows that touch leave no gap and load no row twice.

## Schema changes

**Schema**: The names and types of the fields. In DuckDB, a schema is also a group of tables, such as `raw`.

**Schema drift**: The source changes its shape: a field is added, removed or renamed, or its type changes.

**Data contract**: A written rule about which fields must arrive, with which types, and what happens when they do not.

**Evolve and freeze**: Two contract settings in dlt. Evolve accepts the change. Freeze stops the load.

**Quarantine**: A separate place for rows that break a rule, each with the reason. The good rows still load.

**Freshness**: How old the newest row in the warehouse is.

## dlt

**dlt**: A Python library for extract and load. It finds types, creates tables and saves the state.

**Resource**: In dlt, a function that yields the rows of one table.

**dlt source**: In dlt, a group of resources, such as all the endpoints of one API.

**Write disposition**: What dlt does with the rows already in the table: append to them, replace them, or merge into them.

**Child table**: A table dlt makes from a list inside a row, here `bookings__extras`. The column `_dlt_parent_id` points at the parent row.
