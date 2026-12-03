# SQL over a Parquet file

Chapter section 10. DuckDB can run SQL **on a Parquet file in place**: `FROM 'path/to/file.parquet'`. The answer comes back to Polars with `.pl()`. The same question can also be asked with Polars expressions, and the two answers must agree.

Write `sql_totals(path, min_total)`. The file has the columns `country` and `total` (total may be null). Use **DuckDB and SQL** to return a Polars DataFrame with the columns `country`, `revenue` (sum of `total`) and `orders` (number of rows), counting only the rows with `total >= min_total`, grouped by `country` and **sorted by `country`**. Rows with a null total are not counted at all (they fail the condition).

`path` is a `pathlib.Path`. In the SQL text write the path with `path.as_posix()` (forward slashes also work on Windows) and put it in single quotes.

## Example

```python
# the file holds DE 10.0, DE 20.0, FR 5.0, FR None
sql_totals(path, 8.0).to_dicts()
# [{'country': 'DE', 'revenue': 30.0, 'orders': 2}]
```
