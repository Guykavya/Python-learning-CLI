import polars as pl


def revenue_by_country(df):
    return (
        df.group_by("country")
        .agg(pl.col("total").sum().alias("revenue"))
        .sort(["revenue", "country"], descending=[True, False])
    )
