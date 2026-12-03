# Build a lazy query

Chapter section 7. `pl.scan_parquet(path)` does **not** read the data: it returns a **LazyFrame**, a plan. Each verb adds a step to the plan, and nothing runs until `collect()`. Polars can then read only the columns the plan needs and push filters down into the reader.

Write two functions:

- `build_query(path, country)` returns a **`pl.LazyFrame`** (not a DataFrame) that, when collected, gives one row per `month` for the given `country`: the columns `month` and `revenue` (sum of `total`), **sorted by `month`**. The file has the columns `order_id`, `country`, `month`, `total`.
- `run_query(lazy)` collects a LazyFrame and returns the resulting `DataFrame`.

The result must equal the same question asked on the eagerly read file.

## Example

```python
lf = build_query(path, "DE")
type(lf).__name__          # 'LazyFrame'
lf.collect_schema().names()   # ['month', 'revenue']   (the schema is known without reading the data)
run_query(lf).to_dicts()      # [{'month': '2026-01', 'revenue': 30.0}, ...]
```
