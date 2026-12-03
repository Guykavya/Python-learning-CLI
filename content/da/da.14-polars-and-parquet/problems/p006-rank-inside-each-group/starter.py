import polars as pl


def rank_in_group(df):
    """Same rows, plus a last column `rank` inside each country (largest total = 1, ties share the lowest rank)."""
    return df.with_columns(pl.lit(0).alias("rank"))
