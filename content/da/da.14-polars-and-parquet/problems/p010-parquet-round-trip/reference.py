import polars as pl


def roundtrip(df, path):
    df.write_parquet(path)
    return pl.read_parquet(path)
