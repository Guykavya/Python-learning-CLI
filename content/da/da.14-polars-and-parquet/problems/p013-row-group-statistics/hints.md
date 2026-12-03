## Hint 1

What does `pq.read_metadata(path)` give you without reading any data? How many row groups does it say there are, and how do you find the chunk of *your* column inside a row group (by position or by name)?

## Hint 2

```text
meta = pq.read_metadata(path)
for i in range(meta.num_row_groups):
    rg = meta.row_group(i)
    for j in range(rg.num_columns):
        chunk = rg.column(j)
        if chunk.path_in_schema == column:
            result.append((rg.num_rows, chunk.statistics.min, chunk.statistics.max))
```
