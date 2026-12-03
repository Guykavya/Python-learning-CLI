## Approach

DuckDB reads the Parquet footer and only the two needed columns, applies `WHERE`, groups and sorts, and `.pl()` hands the result to Polars. A null `total` makes `total >= 8.0` null in SQL as well, so those rows are filtered out, exactly like Polars `filter`.

## Code

```python
import duckdb


def sql_totals(path, min_total):
    file_name = path.as_posix()
    query = (
        "SELECT country, SUM(total) AS revenue, COUNT(*) AS orders "
        f"FROM '{file_name}' WHERE total >= {float(min_total)} "
        "GROUP BY country ORDER BY country"
    )
    return duckdb.sql(query).pl()
```

## Complexity

Linear in the size of the two columns read. Statistics in the footer let DuckDB skip row groups too.

## Another way

The Polars expression version: `pl.scan_parquet(path).filter(pl.col("total") >= min_total).group_by("country").agg(pl.col("total").sum().alias("revenue"), pl.len().alias("orders")).sort("country").collect()`. The dtypes differ a little (`orders` is `Int64` in DuckDB and `UInt32` in Polars), so compare the two with `check_dtypes=False` and floats with a tolerance.
