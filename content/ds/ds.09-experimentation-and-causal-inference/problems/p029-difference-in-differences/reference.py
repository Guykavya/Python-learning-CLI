import pandas as pd


def did(df):
    m = df.groupby(["treated", "post"])["y"].mean()
    before_after = float(m[1, 1] - m[1, 0])
    return {"did": before_after - float(m[0, 1] - m[0, 0]), "post_difference": float(m[1, 1] - m[0, 1]), "before_after_treated": before_after}
