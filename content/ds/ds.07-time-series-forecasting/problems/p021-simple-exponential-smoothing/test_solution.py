import numpy as np
import pandas as pd
import pytest
from statsmodels.tsa.holtwinters import SimpleExpSmoothing

from solution import ses_fit, ses_forecast


def test_example():
    one_step, level = ses_fit([10, 12], 0.5, 10)
    assert np.allclose(one_step, [10, 10]) and abs(level - 11) < 1e-12, "one_step[t] is the level BEFORE y[t] is used; the level after y1 is 0.5*12 + 0.5*10 = 11."


@pytest.mark.parametrize("alpha", [0.05, 0.3, 0.9])
def test_matches_statsmodels(alpha):
    y = pd.Series(np.random.default_rng(0).normal(100, 10, 120).cumsum() / 10 + 200)
    one_step, level = ses_fit(y, alpha, y.iloc[0] + 5)
    fit = SimpleExpSmoothing(y, initialization_method="known", initial_level=y.iloc[0] + 5).fit(smoothing_level=alpha, optimized=False)
    assert np.allclose(one_step, fit.fittedvalues.to_numpy(), atol=1e-9), "one-step forecasts must equal statsmodels' fitted values."
    assert abs(level - fit.forecast(1).iloc[0]) < 1e-9, "the final level is the forecast of every future step."
    assert np.allclose(ses_forecast(level, 5), fit.forecast(5).to_numpy()), "the forecast is flat."


def test_special_cases():
    y = np.array([4.0, 9.0, 5.0, 7.0])
    one_step, level = ses_fit(y, 1.0, 1.0)
    assert np.allclose(one_step, [1.0, 4.0, 9.0, 5.0]) and level == 7.0, "alpha = 1 is the naive forecast: yesterday's value."
    one_step, level = ses_fit(y, 0.0, 6.0)
    assert np.allclose(one_step, 6.0) and level == 6.0, "alpha = 0: the level never moves."


def test_bad_alpha():
    for a in (-0.1, 1.5):
        with pytest.raises(ValueError):
            ses_fit([1.0, 2.0], a, 1.0)
