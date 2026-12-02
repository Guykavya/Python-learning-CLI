import numpy as np
import pandas as pd
import pytest

from solution import mase


def test_example():
    assert abs(mase([12, 14], [11, 15], [10, 12, 14, 11, 13, 15], m=3) - 1.0) < 1e-12, "scale = mean(|y[3:] - y[:3]|) = 1; MAE = 1."


def test_scale_comes_from_the_training_history():
    y_train = pd.Series([100.0, 120, 90, 110, 130, 100, 105, 125, 95])
    scale = np.mean(np.abs(y_train.to_numpy()[7:] - y_train.to_numpy()[:-7]))
    assert abs(mase([100, 100], [110, 90], y_train, m=7) - 10.0 / scale) < 1e-12, "MASE = MAE / in-sample seasonal-naive MAE (computed from y_train, not from y_true)."


def test_the_seasonal_naive_on_its_own_history_has_mase_one():
    r = np.random.default_rng(0)
    y = 50 + 10 * np.sin(2 * np.pi * np.arange(100) / 7) + r.normal(0, 2, 100)
    assert abs(mase(y[7:], y[:-7], y, m=7) - 1.0) < 1e-12, "the seasonal naive forecast of the training data has MASE exactly 1 (it IS the scale)."


def test_scale_free():
    r = np.random.default_rng(1)
    y = 20 + r.normal(0, 3, 60)
    t, p = r.normal(20, 3, 10), r.normal(20, 3, 10)
    assert abs(mase(t, p, y, 7) - mase(1000 * t, 1000 * p, 1000 * y, 7)) < 1e-9, "MASE does not change when the whole series is multiplied by a constant."


def test_errors():
    with pytest.raises(ValueError):
        mase([1], [1], [1, 2, 3], m=7)
    with pytest.raises(ValueError):
        mase([1], [1], [5.0] * 20, m=7)
