## Approach

Open the footer, loop over the row groups, and in each find the column chunk by `path_in_schema`. Its `statistics` hold `min` and `max`. The row count comes from the row group, not the chunk.

## Code

```python
import pyarrow.parquet as pq


def row_group_info(path, column):
    meta = pq.read_metadata(path)
    result = []
    for i in range(meta.num_row_groups):
        group = meta.row_group(i)
        for j in range(group.num_columns):
            chunk = group.column(j)
            if chunk.path_in_schema == column:
                result.append((group.num_rows, chunk.statistics.min, chunk.statistics.max))
    return result
```

## Complexity

O(g * c) for g row groups and c columns, independent of the number of rows.

## Another way

`pq.ParquetFile(path).metadata` is the same object. To get the column index once, `meta.schema.names.index(column)` avoids the inner loop (fine for flat schemas).

Read your result as a story: if the (min, max) ranges of different groups overlap heavily, a filter on that column cannot skip groups; if they are disjoint, it can skip most of them.
