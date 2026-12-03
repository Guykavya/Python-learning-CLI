## Approach

`write_parquet(root, partition_by=column)` creates `root/column=value/00000000.parquet` for each distinct value. The folder name carries the value, which is why a filter on that column can skip every other folder without opening a file. (Polars also keeps the column inside the files.)

## Code

```python
def write_partitioned(df, root, column):
    df.write_parquet(root, partition_by=column)
```

## Complexity

O(n) to split and write. Reading with a filter on the partition column touches only the matching folder.

## Another way

`partition_by` accepts a list for two levels (`root/country=DE/month=2026-01/...`). `pyarrow.parquet.write_to_dataset(table, root, partition_cols=[column])` does the same through pyarrow, but then the column is removed from the files and only stored in the folder name.

When is it a bad idea? A column with thousands of distinct values makes thousands of tiny files: partition by a low-cardinality column that you filter on often.
