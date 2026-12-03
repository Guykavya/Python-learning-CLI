# A partitioned dataset

Chapter section 9. A **partitioned (hive-style) dataset** is a folder with one sub-folder per value of a column: `root/country=DE/00000000.parquet`, `root/country=FR/...`. A query that filters on `country` opens only the matching folder.

Write `write_partitioned(df, root, column)`. It writes `df` to the folder `root` as a Parquet dataset partitioned by `column` (a pathlib `Path`; the folder does not exist yet). Return nothing. The test then checks the folder names and reads the dataset back with a filter.

## Example

```python
df = pl.DataFrame({"country": ["DE", "FR", "DE"], "total": [10.0, 5.0, 20.0]})
write_partitioned(df, root, "country")
sorted(p.name for p in root.iterdir())          # ['country=DE', 'country=FR']
pl.scan_parquet(root).filter(pl.col("country") == "DE").collect()["total"].to_list()   # [10.0, 20.0]
```
