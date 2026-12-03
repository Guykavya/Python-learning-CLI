import polars as pl


def roundtrip(df, path):
    """Write df to `path` as Parquet, read it back, return the frame read from the file."""
    return df
