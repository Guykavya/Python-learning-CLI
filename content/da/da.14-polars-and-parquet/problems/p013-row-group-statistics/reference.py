import pyarrow.parquet as pq


def row_group_info(path, column):
    meta = pq.read_metadata(path)
    result = []
    for i in range(meta.num_row_groups):
        group = meta.row_group(i)
        for j in range(group.num_columns):
            chunk = group.column(j)
            if chunk.path_in_schema == column:
                result.append((group.num_rows, chunk.statistics.min, chunk.statistics.max))
    return result
