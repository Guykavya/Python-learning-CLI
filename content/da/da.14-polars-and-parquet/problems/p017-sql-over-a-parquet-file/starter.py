import duckdb
import polars as pl


def sql_totals(path, min_total):
    """DuckDB SQL over the Parquet file: country, revenue, orders (total >= min_total), sorted by country."""
    return pl.DataFrame()
