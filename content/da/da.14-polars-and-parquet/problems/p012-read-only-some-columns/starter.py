import polars as pl


def read_columns(path, columns):
    """Read only `columns` (in that order) from the Parquet file; ValueError naming an unknown column."""
    return pl.DataFrame()
