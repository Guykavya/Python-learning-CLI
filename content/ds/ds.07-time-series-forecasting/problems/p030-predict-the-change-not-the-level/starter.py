import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor


def f_gbm_relative(y_train, h, X_tr=None, X_future=None):
    return np.full(h, float(y_train.iloc[-1]))
