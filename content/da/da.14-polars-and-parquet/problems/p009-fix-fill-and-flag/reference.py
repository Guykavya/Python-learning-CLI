import polars as pl


def fill_and_flag(df):
    return df.with_columns(
        pl.col("score").is_null().alias("was_missing"),
        pl.col("score").fill_null(0.0),
    )
