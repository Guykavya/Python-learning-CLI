import numpy as np
import pandas as pd


def backtest(y, forecaster, h=14, initial=500, step=14, window=None, X=None):
    o = initial
    fc = np.asarray(forecaster(y.iloc[:o], h, X_tr=None, X_future=None), dtype=float)
    rows = [(y.index[o - 1], y.index[o + k], k + 1, float(y.iloc[o + k]), fc[k]) for k in range(h)]
    return pd.DataFrame(rows, columns=["origin", "date", "horizon", "actual", "forecast"])
