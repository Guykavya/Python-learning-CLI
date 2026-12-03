import pyarrow.parquet as pq


def parquet_schema(path):
    """Return {column name: str(arrow type)} using only the footer of the file."""
    return {}
