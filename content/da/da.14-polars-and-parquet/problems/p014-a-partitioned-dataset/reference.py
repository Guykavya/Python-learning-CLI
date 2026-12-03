def write_partitioned(df, root, column):
    df.write_parquet(root, partition_by=column)
