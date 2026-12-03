## Hint 1

If you want the column names and types of a 50 GB file, which part of the file do you really need? Which `pyarrow.parquet` function reads only that part, and what does it return?

## Hint 2

```text
import pyarrow.parquet as pq
schema = pq.read_schema(path)
return {field.name: str(field.type) for field in schema}
```
A pyarrow schema iterates over its fields.
