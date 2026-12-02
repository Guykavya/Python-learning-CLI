import pandas as pd


def did(df):
    m = df.groupby(["treated", "post"])["y"].mean()
    return {"did": float(m[1, 1] - m[0, 1]), "post_difference": float(m[1, 1] - m[0, 1]), "before_after_treated": float(m[1, 1] - m[1, 0])}
