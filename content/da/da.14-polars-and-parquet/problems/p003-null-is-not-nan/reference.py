def null_report(df):
    nulls = {name: int(df[name].null_count()) for name in df.columns}
    nans = {}
    for name in df.columns:
        if df[name].dtype.is_float():
            nans[name] = int(df[name].is_nan().sum())
    return {"nulls": nulls, "nans": nans}
