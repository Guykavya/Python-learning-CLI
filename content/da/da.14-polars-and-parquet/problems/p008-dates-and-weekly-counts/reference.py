import polars as pl


def weekly_counts(df):
    week = pl.col("ordered").str.to_date("%Y-%m-%d", strict=False).dt.truncate("1w")
    return (
        df.select(week.alias("week"))
        .drop_nulls()
        .group_by("week")
        .agg(pl.len().alias("orders"))
        .sort("week")
    )
