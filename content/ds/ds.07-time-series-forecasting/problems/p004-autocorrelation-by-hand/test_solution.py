import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import acf as sm_acf

from solution import acf


def test_example():
    a = acf([1, 2, 3, 4], 2)
    assert np.allclose(a, [1.0, 0.25, -0.3]), "acf[0] = 1; acf[1] = 1.25 / 5 = 0.25; acf[2] = ((0.5)(-1.5) + (1.5)(-0.5)) / 5 = -0.3."


def test_matches_statsmodels():
    r = np.random.default_rng(0)
    for y in [r.normal(size=300), np.cumsum(r.normal(size=300)), 10 + np.sin(np.arange(200) / 5) + r.normal(0, 0.2, 200)]:
        ours = acf(y, 20)
        assert len(ours) == 21, "nlags + 1 values: lags 0 to nlags."
        assert np.allclose(ours, sm_acf(y, nlags=20, fft=False), atol=1e-10), "same convention as statsmodels: centre on the mean of the WHOLE series, one denominator for every lag."


def test_weekly_series_peaks_at_lag_7():
    r = np.random.default_rng(1)
    weekly = np.tile([3.0, 4, 5, 6, 9, 12, 5], 60) + r.normal(0, 0.5, 420)
    a = acf(weekly, 14)
    assert int(np.argmax(a[1:11])) + 1 == 7, "in a weekly series the strongest autocorrelation among lags 1-10 is at lag 7."
    assert a[7] > 0.8 and a[3] < 0.2, f"lag 7 should be strong (above 0.8) and lag 3 weak, got lag 7 = {a[7]:.2f} and lag 3 = {a[3]:.2f}: divide by the lag-0 sum of squares of the centred series."


def test_accepts_a_pandas_series():
    s = pd.Series(np.random.default_rng(2).normal(size=50))
    assert np.allclose(acf(s, 5), sm_acf(s.to_numpy(), nlags=5, fft=False)), "a pandas Series must work too and match statsmodels: convert it with to_numpy and use the overall mean and the same denominator at every lag."
