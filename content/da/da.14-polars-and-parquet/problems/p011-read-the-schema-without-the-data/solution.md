## Approach

`pq.read_schema(path)` opens the file, reads the footer and returns the schema, without decoding a single column chunk. Turning each field into `name: str(type)` gives a plain dict.

## Code

```python
import pyarrow.parquet as pq


def parquet_schema(path):
    schema = pq.read_schema(path)
    return {field.name: str(field.type) for field in schema}
```

## Complexity

O(c) for c columns, independent of the number of rows: only the footer is read.

## Another way

`pl.read_parquet_schema(path)` (or `pl.scan_parquet(path).collect_schema()`) gives the Polars types (`String`, `Float64`) instead of the Arrow names. `pq.ParquetFile(path).schema_arrow` is another route to the same footer.
