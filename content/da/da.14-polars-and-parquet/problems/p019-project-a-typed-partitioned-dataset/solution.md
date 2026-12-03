## Approach

Text first, types second, key third, derived columns last. The duplicate rule must run on the **typed** `sale_id` after the rows without an id are gone, and `total` needs numeric `unit_price` and `units`. The two date formats are parsed separately (each with `strict=False`, so a non-matching text is null) and `pl.coalesce` takes the first one that worked. `day/month/year` and `year-month-day` cannot be confused because the format strings are strict about the position of the year.

## Code

```python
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
```

## Complexity

Linear in the number of rows for cleaning; the final sort is O(n log n). `summary` reads three columns and only the folders its filter allows.

## Another way

Clean with several small functions (one per rule) and test each on its own. `read_csv(..., schema_overrides=...)` can type some columns at read time, but the dirty ones (`$`, `n/a`) must stay text until you have cleaned them: that is why every column is read as text.
