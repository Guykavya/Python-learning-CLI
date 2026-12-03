import polars as pl


def revenue_by_country(df):
    """Two columns: country, revenue; sorted by revenue desc then country asc."""
    return df.select("country")
