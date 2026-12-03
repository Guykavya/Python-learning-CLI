## Hint 1

Do the rules one at a time, on paper, for the example rows. Which rule must come before the duplicate rule (what must be true about the key)? Which rule must come after the types are right (what does `total` need)? How do you make two date formats work for one column?

## Hint 2

```text
raw = pl.read_csv(csv_text.encode(), infer_schema=False)   # everything is text
clean = raw.lazy()
    .filter(sale_id is not null)
    .with_columns(shop: strip, lower, "" -> null;  unit_price: remove [$,] then cast(strict=False);
                  units: cast(strict=False);  day: coalesce(parse %Y-%m-%d, parse %d/%m/%Y);  sale_id: cast Int64)
    .unique(subset="sale_id", keep="last", maintain_order=True)
    .with_columns(total = price * units, month = strftime("%Y-%m") or "unknown")
    .sort("sale_id").collect()
clean.write_parquet(out_dir, partition_by="month")
```
`pl.coalesce(a, b)` takes the first non-null of its arguments.

## Hint 3

```text
summary: pl.scan_parquet(out_dir)
           .filter(month != "unknown")
           .group_by("month", "shop").agg(sum of total as revenue, pl.len() as orders)
           .sort("month", "shop").collect()
```
