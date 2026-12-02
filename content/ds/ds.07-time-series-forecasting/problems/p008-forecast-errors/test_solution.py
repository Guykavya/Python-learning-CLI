import numpy as np
import pandas as pd
import pytest

import solution as s

A = [100, 200, 300]
F = [110, 180, 330]


def test_values():
    assert abs(s.mae(A, F) - 20.0) < 1e-9, "MAE = mean(|-10|, |20|, |-30|) = 20."
    assert abs(s.rmse(A, F) - np.sqrt(1400 / 3)) < 1e-9, "RMSE = sqrt((100 + 400 + 900) / 3)."
    assert abs(s.mape(A, F) - 0.1) < 1e-9, "each term is |e| / actual = 0.1."
    assert abs(s.smape(A, F) - (20 / 210 + 40 / 380 + 60 / 630) / 3) < 1e-9, "sMAPE term: 2|e| / (|a| + |f|)."
    assert abs(s.bias(A, F) - 20 / 3) < 1e-9, "bias = mean(forecast - actual) = +6.667: the forecast is too high on average."


def test_return_plain_floats_and_accept_series():
    out = s.mae(pd.Series(A), pd.Series(F))
    assert isinstance(out, float), "return a Python float."


def test_mape_refuses_zero_actuals():
    with pytest.raises(ValueError):
        s.mape([10, 0, 12], [9, 1, 11])


def test_smape_handles_double_zero():
    assert s.smape([0, 10], [0, 10]) == 0.0, "when actual and forecast are both 0 the term is 0, not nan."
    assert abs(s.smape([0, 10], [5, 10]) - 1.0) < 1e-9, "a forecast of 5 for an actual 0: 2*5 / 5 = 2, averaged with 0 gives 1."


def test_length_mismatch_raises():
    for f in (s.mae, s.rmse, s.mape, s.smape, s.bias):
        with pytest.raises(ValueError):
            f([1, 2, 3], [1, 2])


def test_bias_sign():
    assert s.bias([10, 10], [12, 14]) == 3.0 and s.bias([10, 10], [8, 6]) == -3.0, "positive bias = forecasts above the actuals."
