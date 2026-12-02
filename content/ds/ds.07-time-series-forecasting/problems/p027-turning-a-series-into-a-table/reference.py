import pandas as pd


def lag_table(y, lags, rolls):
    if any(j < 1 for j in lags):
        raise ValueError("every lag must be at least 1")
    X = pd.DataFrame({f"lag{j}": y.shift(j) for j in lags})
    for w in rolls:
        X[f"roll{w}"] = y.shift(1).rolling(w).mean()
    X = X.dropna()
    return X, y.loc[X.index]
