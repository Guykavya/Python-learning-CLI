import pyarrow.parquet as pq


def row_group_info(path, column):
    """List of (rows, min, max) per row group for `column`, read from the footer only."""
    return []
