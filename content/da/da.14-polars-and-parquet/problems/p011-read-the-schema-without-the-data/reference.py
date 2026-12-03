import pyarrow.parquet as pq


def parquet_schema(path):
    schema = pq.read_schema(path)
    return {field.name: str(field.type) for field in schema}
