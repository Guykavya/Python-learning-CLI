import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing


def f_hw(y_train, h, X_tr=None, X_future=None):
    fit = ExponentialSmoothing(np.log(y_train), trend="add", damped_trend=True, seasonal="add",
                               seasonal_periods=7, initialization_method="estimated").fit()
    return np.exp(np.asarray(fit.forecast(h), dtype=float))
