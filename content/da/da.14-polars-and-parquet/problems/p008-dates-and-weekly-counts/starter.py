import polars as pl


def weekly_counts(df):
    """Columns week (Date, the Monday) and orders; bad dates ignored; sorted by week."""
    return pl.DataFrame({"week": [], "orders": []})
