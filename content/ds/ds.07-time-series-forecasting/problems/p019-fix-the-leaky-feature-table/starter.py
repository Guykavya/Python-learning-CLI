import pandas as pd


def make_features(s):
    return pd.DataFrame({
        "lag1": s.shift(1),
        "lag7": s.shift(7),
        "roll7": s.rolling(7).mean(),
        "smooth": s.rolling(5, center=True).mean(),
        "growth": s.pct_change().shift(-1),
        "z": (s.shift(1) - s.mean()) / s.std(),
    })
