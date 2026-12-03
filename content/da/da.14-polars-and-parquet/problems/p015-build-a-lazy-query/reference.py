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
