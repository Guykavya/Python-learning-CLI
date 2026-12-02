import pandas as pd


def split_leave_last(df, k=3):
    return df.iloc[: len(df) - k].reset_index(drop=True), df.iloc[len(df) - k:].reset_index(drop=True)
