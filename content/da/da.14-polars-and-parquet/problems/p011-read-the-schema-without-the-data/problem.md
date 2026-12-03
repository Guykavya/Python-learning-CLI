# Read the schema without the data

Chapter section 8. A Parquet file ends with a **footer** that holds the schema, the row counts and the statistics. To learn the column names and types you only need the footer, not the data. `pyarrow.parquet.read_schema(path)` reads just that.

Write `parquet_schema(path)`. It returns a dict `{column name: type as text}` in file order, where the type text is `str(field.type)` of the pyarrow field (for example `"int64"`, `"double"`, `"date32[day]"`). It must use only the footer: the test damages the data pages of a file, and your function must still work on it, while a full `read_parquet` of that file fails.

Note: Polars writes its strings as `large_string`, so a Polars String column reports `"large_string"`.

## Example

```python
# a file written from pl.DataFrame({"id": [1, 2], "name": ["a", "b"], "score": [1.5, 2.0]})
parquet_schema(path)
# {'id': 'int64', 'name': 'large_string', 'score': 'double'}
```
