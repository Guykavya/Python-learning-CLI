import polars as pl


def fill_and_flag(df):
    out = df.with_columns(pl.col("score").fill_null(0.0))
    out = out.with_columns((pl.col("score") == None).cast(pl.Int8).alias("was_missing"))
    return out
