import numpy as np
import pandas as pd

import solution as s

Y = pd.Series([10, 12, 14, 13, 20, 30, 16, 12, 14, 15, 17, 24, 36, 18], dtype=float, index=pd.date_range("2024-01-01", periods=14))


def test_mean_and_naive():
    assert np.allclose(s.f_mean(Y, 3), [251 / 14] * 3), "the mean of all 14 values is 251/14, repeated h times."
    assert np.allclose(s.f_naive(Y, 4), [18, 18, 18, 18]), "naive repeats the last value."


def test_seasonal_naive_cycles_through_the_last_season():
    assert np.allclose(s.f_snaive(Y, 9), [12, 14, 15, 17, 24, 36, 18, 12, 14]), "repeat the last 7 values in order, cycling when h > 7 (k % m)."
    assert np.allclose(s.f_snaive(Y, 4, m=2), [36, 18, 36, 18]), "m is a parameter."


def test_drift():
    expected = 18 + 8 / 13 * np.arange(1, 5)
    assert np.allclose(s.f_drift(Y, 4), expected), "slope = (last - first) / (n - 1) = 8/13; step k adds k * slope to the last value."


def test_seasonal_average():
    assert np.allclose(s.f_savg(Y, 9, weeks=2), [11, 13, 14.5, 15, 22, 33, 17, 11, 13]), "average the last `weeks` seasons position by position."
    assert np.allclose(s.f_savg(Y, 3, weeks=1), [12, 14, 15]), "one week of averaging is the seasonal naive."


def test_seasonal_naive_plus_drift():
    assert np.allclose(s.f_snaive_drift(Y, 9), [15, 17, 18, 20, 27, 39, 21, 18, 20]), "c = mean(y[7:] - y[:-7]) = 3; steps 1-7 add c, steps 8-14 add 2c."


def test_shapes_and_ignored_covariates():
    for f in (s.f_mean, s.f_naive, s.f_snaive, s.f_drift, s.f_savg, s.f_snaive_drift):
        out = f(Y, 5, X_tr=None, X_future=None) if f is not s.f_savg else f(Y, 5, X_tr=None, X_future=None, weeks=2)
        assert np.shape(out) == (5,) and np.all(np.isfinite(out)), f"{f.__name__} must return h finite numbers and accept X_tr / X_future."
