import polars as pl


def rank_in_group(df):
    return df.with_columns(
        pl.col("total").rank(method="min", descending=True).over("country").alias("rank")
    )
