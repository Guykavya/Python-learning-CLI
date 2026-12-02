## Hint 1

Where does a `ColumnTransformer` normally get column names? What can you pass in their place?

## Hint 2

```text
("num", num_pipeline, make_column_selector(dtype_include=np.number))
("cat", cat_pipeline, make_column_selector(dtype_exclude=np.number))
```
