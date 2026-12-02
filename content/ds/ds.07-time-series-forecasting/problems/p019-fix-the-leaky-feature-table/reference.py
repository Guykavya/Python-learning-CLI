import pandas as pd


def make_features(s):
    lag1 = s.shift(1)
    return pd.DataFrame({
        "lag1": lag1,
        "lag7": s.shift(7),
        "roll7": s.shift(1).rolling(7).mean(),
        "smooth": s.shift(1).rolling(5).mean(),
        "growth": s.pct_change().shift(1),
        "z": (lag1 - lag1.expanding().mean()) / lag1.expanding().std(),
    })
