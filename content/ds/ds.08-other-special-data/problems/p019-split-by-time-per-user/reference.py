import pandas as pd


def split_leave_last(df, k=3):
    d = df.sort_values(["user", "ts", "item"]).reset_index(drop=True)
    from_end = d.groupby("user").cumcount(ascending=False)
    size = d.groupby("user")["item"].transform("size")
    held_out = (from_end < k) & (size > k)
    return d[~held_out].reset_index(drop=True), d[held_out].reset_index(drop=True)
