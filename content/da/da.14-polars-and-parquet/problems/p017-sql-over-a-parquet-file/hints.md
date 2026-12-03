## Hint 1

How do you name a Parquet file as a table in a DuckDB query? Which clause keeps only the rows with `total >= min_total`, and which function counts rows per group? How does the answer become a Polars frame?

## Hint 2

```text
query = f"SELECT country, SUM(total) AS revenue, COUNT(*) AS orders
          FROM '{path.as_posix()}' WHERE total >= {min_total}
          GROUP BY country ORDER BY country"
return duckdb.sql(query).pl()
```
Write the f-string on one line or with triple quotes; do not put quotes of the same kind inside `{...}`.
