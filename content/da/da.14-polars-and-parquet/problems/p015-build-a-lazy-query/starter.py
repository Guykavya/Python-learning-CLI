import polars as pl


def build_query(path, country):
    """Return a LazyFrame: month, revenue for `country`, sorted by month."""
    return pl.read_parquet(path)


def run_query(lazy):
    """Collect a LazyFrame into a DataFrame."""
    return lazy
