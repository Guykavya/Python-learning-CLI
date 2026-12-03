import polars as pl


def via_pandas(df):
    back = pl.from_pandas(df.to_pandas())
    changed = [name for name in df.columns if df.schema[name] != back.schema[name]]
    return back, changed
