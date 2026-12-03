# Project: a typed, partitioned dataset

Chapter section 12. Build the whole pipeline of the project, on a **different** messy file: clean the text, give every column its type, write a partitioned Parquet dataset, and answer a question with one lazy query.

The CSV text has the header `sale_id,shop,unit_price,units,day`. Write two functions.

## `build_dataset(csv_text, out_dir)`

`csv_text` is the whole file as a string (read it from memory; there is no file). `out_dir` is a `pathlib.Path` for a folder that does not exist yet. **Read every column as text first** (`infer_schema=False`), then clean with these rules:

1. `shop`: strip spaces, lower-case; an empty text becomes `null`.
2. `unit_price`: remove every `$` and `,`; whatever is still not a number (like `n/a`) becomes `null`. Type `Float64`.
3. `units`: an integer, or `null` (like `two`). Type `Int64`.
4. `day`: two accepted formats, `2026-04-02` (year-month-day) and `07/05/2026` (**day**/month/year, so 7 May); anything else becomes `null`. Type `Date`.
5. `sale_id`: type `Int64`. A row **without** a `sale_id` is dropped.
6. A `sale_id` that appears more than once keeps the **last** row (the later row is the correction).
7. Add `total = unit_price * units` (`Float64`) and `month`, text like `2026-04` from the date; an unknown date gives the month `unknown`.

Then write the cleaned table to `out_dir` as a Parquet dataset **partitioned by `month`**, and **return the cleaned DataFrame**, sorted by `sale_id`, with the columns in this order: `sale_id, shop, unit_price, units, day, total, month`.

## `summary(out_dir)`

Read the dataset **lazily** and return a DataFrame with the columns `month`, `shop`, `revenue` (sum of `total`) and `orders` (number of rows), for all rows whose month is **not** `unknown`, one row per month and shop, **sorted by month and then shop** (a `null` shop sorts first, which is the Polars default).

## Example

```python
csv_text = "sale_id,shop,unit_price,units,day\n1, A ,$2.50,4,2026-01-02\n1,a,3,4,2026-01-02\n"
out = build_dataset(csv_text, tmp / "ds")
out.to_dicts()
# [{'sale_id': 1, 'shop': 'a', 'unit_price': 3.0, 'units': 4, 'day': datetime.date(2026, 1, 2),
#   'total': 12.0, 'month': '2026-01'}]
summary(tmp / "ds").to_dicts()
# [{'month': '2026-01', 'shop': 'a', 'revenue': 12.0, 'orders': 1}]
```
