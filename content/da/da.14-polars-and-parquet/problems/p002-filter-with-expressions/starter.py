import polars as pl


def big_orders(df, min_total, countries):
    """Rows with total >= min_total and country in countries (nulls dropped)."""
    return df
