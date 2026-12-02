import pandas as pd


def lag_table(y, lags, rolls):
    X = pd.DataFrame({f"lag{j}": y.shift(j) for j in lags})
    for w in rolls:
        X[f"roll{w}"] = y.rolling(w).mean()
    X = X.dropna()
    return X, y.loc[X.index]
