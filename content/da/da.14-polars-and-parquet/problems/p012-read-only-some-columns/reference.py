import polars as pl


def read_columns(path, columns):
    try:
        return pl.read_parquet(path, columns=columns)
    except pl.exceptions.ColumnNotFoundError:
        names = pl.read_parquet_schema(path)
        missing = [c for c in columns if c not in names]
        raise ValueError("unknown column(s): " + ", ".join(missing)) from None
