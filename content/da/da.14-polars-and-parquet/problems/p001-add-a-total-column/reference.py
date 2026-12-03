import polars as pl


def add_total(df):
    return df.with_columns((pl.col("price") * pl.col("qty")).alias("total"))
