## Hint 1

You need two small pipelines (one per kind of column) and one `ColumnTransformer` that says which pipeline gets which columns.

## Hint 2

```text
num = make_pipeline(SimpleImputer("median"), StandardScaler())
cat = make_pipeline(SimpleImputer("most_frequent"), OneHotEncoder(handle_unknown="ignore", sparse_output=False))
ColumnTransformer([("num", num, num_cols), ("cat", cat, cat_cols)])      # remainder defaults to "drop"
```
