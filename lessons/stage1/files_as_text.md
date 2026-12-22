# CSV files are only text

Linh wants the bookings broken down by city and commission. The list of homestays is not in the app. Someone types it by hand into a sheet, and An gets it as a CSV file: `data/files/listings.csv`.

## A CSV has no types

Look at the first lines. Run this in the course folder:

```bash
head -5 data/files/listings.csv
```

```text
listing_id;name;city;district_code;commission_pct
1;Lotus House;Hanoi;001;12.5
2;Old Quarter Loft;Hanio;002;12,5
3;West Lake Studio;Hanoi;003;10
4;Train Street Room;Hanoi;002;12.5
```

- The first line is the **header**: the column names.
- The **separator** here is `;`, not a comma. One name has a comma inside it: `Rose Villa, Garden View`.
- Nothing says that `district_code` is a code or that `commission_pct` is a number. It is all text.
- People make mistakes: `Hanio`, and `12,5` next to `12.5`.

## What goes wrong when a tool guesses

A tool that reads a CSV must pick a type for each column, so it guesses.

- pandas reads `district_code` as a whole number, so `002` becomes `2`. A spreadsheet often does the same. The code is now wrong.
- In a spreadsheet, whether `12,5` is a number depends on the region set on the computer.

DuckDB guesses more carefully. `DESCRIBE` shows the types it picked:

```bash
python -m source.warehouse "DESCRIBE SELECT * FROM read_csv('data/files/listings.csv')"
```

```text
┌────────────────┬─────────────┬─────────┬─────────┬─────────┬─────────┐
│  column_name   │ column_type │  null   │   key   │ default │  extra  │
│    varchar     │   varchar   │ varchar │ varchar │ varchar │ varchar │
├────────────────┼─────────────┼─────────┼─────────┼─────────┼─────────┤
│ listing_id     │ BIGINT      │ YES     │ NULL    │ NULL    │ NULL    │
│ name           │ VARCHAR     │ YES     │ NULL    │ NULL    │ NULL    │
│ city           │ VARCHAR     │ YES     │ NULL    │ NULL    │ NULL    │
│ district_code  │ VARCHAR     │ YES     │ NULL    │ NULL    │ NULL    │
│ commission_pct │ VARCHAR     │ YES     │ NULL    │ NULL    │ NULL    │
└────────────────┴─────────────┴─────────┴─────────┴─────────┴─────────┘
```

(If you have no `work/warehouse.duckdb` yet, the command first prints a line that says so. That is fine.)

It keeps `002` as text here. It is still a guess, made from a sample of the rows. A new file next week can get different types. So do not let the tool choose.

## Read every column as text

`read_csv` reads a file as if it were a table. Three options control it:

```bash
python -m source.warehouse "SELECT listing_id, city, district_code, commission_pct FROM read_csv('data/files/listings.csv', delim = ';', header = true, all_varchar = true) LIMIT 3"
```

```text
┌────────────┬─────────┬───────────────┬────────────────┐
│ listing_id │  city   │ district_code │ commission_pct │
│  varchar   │ varchar │    varchar    │    varchar     │
├────────────┼─────────┼───────────────┼────────────────┤
│ 1          │ Hanoi   │ 001           │ 12.5           │
│ 2          │ Hanio   │ 002           │ 12,5           │
│ 3          │ Hanoi   │ 003           │ 10             │
└────────────┴─────────┴───────────────┴────────────────┘
```

- `delim = ';'` sets the separator.
- `header = true` says the first line holds the names.
- `all_varchar = true` loads every column as text (`VARCHAR`).

An empty field, such as the commission of listing 12, loads as `NULL`.

## Two steps: raw, then staging

![The listings file with Hanio, 002 and 12,5 is copied unchanged into raw_listings. From raw_listings, stg_listings keeps 002 as text and turns 12,5 into the number 12.50.](../../images/stage1/files_as_text/01_raw_then_staging.png)

- The **raw** table, `raw_listings`, is the file as it is. Mistakes included.
- The **staging** table, `stg_listings`, is built from the raw table. This is where columns get types.

If a type rule is wrong, you fix the SQL and build staging again. You do not need the file a second time.

## CAST stops, TRY_CAST gives NULL

`CAST` changes a value to another type. It stops the whole query at the first value it cannot read:

```bash
python -m source.warehouse "SELECT CAST('12,5' AS DECIMAL(5,2))"
```

```text
Conversion Error: Could not convert string "12,5" to DECIMAL(5,2)
```

(DuckDB also prints the line of the query under this message.)

`DECIMAL(5,2)` is an exact number with up to 5 digits in total, 2 of them after the point.

`TRY_CAST` gives `NULL` for a bad value and goes on. `replace(text, ',', '.')` swaps the comma for a point first:

```bash
python -m source.warehouse "SELECT TRY_CAST('12,5' AS DECIMAL(5,2)) AS comma, TRY_CAST(replace('12,5', ',', '.') AS DECIMAL(5,2)) AS point"
```

```text
┌──────────────┬──────────────┐
│    comma     │    point     │
│ decimal(5,2) │ decimal(5,2) │
├──────────────┼──────────────┤
│         NULL │        12.50 │
└──────────────┴──────────────┘
```

Codes are different. `CAST('002' AS INTEGER)` works and gives `2`, which is wrong for a code. If you never do math with a value, keep it as text.

## Count the NULLs

`TRY_CAST` does not tell you that it failed. Count before and after. `count(column)` counts only the values that are not `NULL`:

```bash
python -m source.warehouse "SELECT count(*) AS total, count(commission_pct) AS has_text, count(TRY_CAST(commission_pct AS DECIMAL(5,2))) AS numbers FROM read_csv('data/files/listings.csv', delim = ';', header = true, all_varchar = true)"
```

```text
┌───────┬──────────┬─────────┐
│ total │ has_text │ numbers │
│ int64 │  int64   │  int64  │
├───────┼──────────┼─────────┤
│    12 │       11 │       7 │
└───────┴──────────┴─────────┘
```

One commission was empty from the start. Four more had text that the cast could not read. Without this count, those four would vanish from Linh's average and nobody would know.

## Your turn

Two exercises use this page. Each task is at the top of its file.

- `exercises/stage1/load_csv_raw.py`: create `raw_listings`. Done means 12 rows, five text columns, values unchanged.
- `exercises/stage1/type_listings.py`: create `stg_listings`. Done means 12 rows, the right types, and `NULL` only where there is no number.

Write your SQL between the triple quotes, save, and press `v` to check.

## Common mistakes

- Leaving out `all_varchar = true`. DuckDB then guesses types in your raw table.
- Fixing `Hanio` in the raw table. Raw data must match the file.
- Using `CAST` on a hand-typed column. One `n/a` stops the load.
- Removing rows that have a bad value with `WHERE`. Keep the row and leave that value `NULL`.
- Turning a code such as `088` into a number.

Press `n` and do the exercise.
