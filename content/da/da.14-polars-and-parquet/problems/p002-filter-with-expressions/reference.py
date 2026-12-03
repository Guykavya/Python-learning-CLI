import polars as pl


def big_orders(df, min_total, countries):
    return df.filter((pl.col("total") >= min_total) & pl.col("country").is_in(countries))
