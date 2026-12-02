import numpy as np
import pytest
from sklearn.linear_model import LinearRegression

from solution import direct_forecast


def test_straight_line():
    f = direct_forecast(np.arange(1.0, 21.0), 2, LinearRegression, n_lags=3)
    assert np.allclose(f, [21, 22], atol=1e-6), "each model learns y[t+k] from the last 3 values: on a straight line that is exact."


def test_a_pure_weekly_pattern_is_forecast_exactly_up_to_two_weeks():
    pattern = np.array([10.0, 12, 15, 11, 20, 30, 17])
    y = np.tile(pattern, 15)
    f = direct_forecast(y, 14, LinearRegression, n_lags=7)
    assert np.allclose(f, np.tile(pattern, 2), atol=1e-6), "one model per horizon, each a linear function of the last 7 values: the pattern is forecast exactly."


class Spy:
    log = []

    def fit(self, X, y):
        Spy.log.append((np.array(X, copy=True), np.array(y, copy=True)))
        return self

    def predict(self, X):
        return np.array([Spy.log[-1][1][-1]])


def test_training_pairs_never_reach_beyond_the_data():
    rng = np.random.default_rng(0)
    y = rng.normal(100, 10, 60)
    Spy.log.clear()
    n_lags, h = 7, 5
    direct_forecast(y, h, Spy, n_lags=n_lags)
    assert len(Spy.log) == h, "one fresh model per horizon (call make_model() once per k)."
    for k, (X, target) in enumerate(Spy.log, start=1):
        assert len(X) == 60 - n_lags + 1 - k, f"horizon {k}: pairs for t = {n_lags - 1} ... {60 - 1 - k}, that is {60 - n_lags + 1 - k} rows, so that t + k never exceeds the last observation."
        assert X.shape[1] == n_lags and np.allclose(X[0], y[:n_lags]), "the first row holds y[0:7], oldest first."
        assert np.isclose(target[-1], y[-1]) and np.isclose(target[0], y[n_lags - 1 + k]), "targets run from y[t+k] at the first t to the last observation."


def test_input_is_not_modified_and_short_series_raise():
    y = np.arange(30.0)
    keep = y.copy()
    direct_forecast(y, 3, LinearRegression, n_lags=7)
    assert np.array_equal(y, keep), "do not modify the input series: work on a copy."
    with pytest.raises(ValueError):
        direct_forecast(np.arange(10.0), 5, LinearRegression, n_lags=7)
