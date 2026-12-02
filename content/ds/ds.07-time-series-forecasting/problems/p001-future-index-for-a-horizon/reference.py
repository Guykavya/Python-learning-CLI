import pandas as pd


def future_index(y_train, h):
    return pd.date_range(y_train.index[-1] + pd.Timedelta(days=1), periods=h, freq="D")
