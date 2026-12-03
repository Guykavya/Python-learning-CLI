## Approach

Start from `scan_parquet` and chain the verbs. Every verb works on the LazyFrame and returns a LazyFrame, so the function ends with a plan, not data. `collect()` in `run_query` runs the optimised plan: Polars reads only `country`, `month` and `total`, and uses the filter while reading.

## Code

```python
import polars as pl


def build_query(path, country):
    return (
        pl.scan_parquet(path)
        .filter(pl.col("country") == country)
        .group_by("month")
        .agg(pl.col("total").sum().alias("revenue"))
        .sort("month")
    )


def run_query(lazy):
    return lazy.collect()
```

## Complexity

Building the plan costs nothing. Running it reads only the three needed columns, and the row groups whose statistics rule out the country can be skipped.

## Another way

The eager version `pl.read_parquet(path).filter(...).group_by(...)` gives the same values but reads every column first. `lazy.explain()` prints the plan (text that changes between Polars versions, so tests never compare it).
