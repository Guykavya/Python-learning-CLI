# Row group statistics

Chapter section 8. A Parquet file is cut into **row groups**. For every column chunk of every row group the footer stores statistics, among them the **minimum and maximum** value. A reader that wants `id > 90` can skip a whole row group whose maximum is below 90, without reading it. That is why **sorted data** makes filters fast: the ranges of different groups do not overlap.

Write `row_group_info(path, column)`. It returns a list with one tuple `(rows, minimum, maximum)` **per row group**, in file order, for the named numeric column, using the metadata of the footer (`pyarrow.parquet.read_metadata`). It must not read the data.

## Example

```python
# ids 0..99 written with row_group_size=25
row_group_info(path, "id")
# [(25, 0, 24), (25, 25, 49), (25, 50, 74), (25, 75, 99)]
```

Hint about the pyarrow API: `meta.row_group(i).column(j)` is the chunk of column number `j`; its `.path_in_schema` is the column name, `.statistics.min` and `.statistics.max` are the values, and `meta.row_group(i).num_rows` is the row count.
