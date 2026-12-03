import io

import polars as pl


def build_dataset(csv_text, out_dir):
    col = pl.col
    raw = pl.read_csv(io.BytesIO(csv_text.encode("utf-8")), infer_schema=False)
    clean = (
        raw.lazy()
        .filter(col("sale_id").is_not_null())
        .with_columns(
            col("sale_id").cast(pl.Int64),
            col("shop").str.strip_chars().str.to_lowercase().replace("", None),
            col("unit_price").str.replace_all(r"[$,]", "").cast(pl.Float64, strict=False),
            col("units").cast(pl.Int64, strict=False),
            pl.coalesce(
                col("day").str.to_date("%Y-%m-%d", strict=False),
                col("day").str.to_date("%d/%m/%Y", strict=False),
            ).alias("day"),
        )
        .unique(subset="sale_id", keep="last", maintain_order=True)
        .with_columns(
            (col("unit_price") * col("units")).alias("total"),
            col("day").dt.strftime("%Y-%m").fill_null("unknown").alias("month"),
        )
        .sort("sale_id")
        .collect()
    )
    clean.write_parquet(out_dir, partition_by="month")
    return clean


def summary(out_dir):
    return (
        pl.scan_parquet(out_dir)
        .filter(pl.col("month") != "unknown")
        .group_by("month", "shop")
        .agg(pl.col("total").sum().alias("revenue"), pl.len().alias("orders"))
        .sort("month", "shop")
        .collect()
    )
