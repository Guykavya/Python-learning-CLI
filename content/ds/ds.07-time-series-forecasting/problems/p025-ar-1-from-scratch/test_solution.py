import numpy as np
import pytest

from solution import fit_ar1, forecast_ar1


def simulate(seed, n=1000, c=3.0, phi=0.7):
    r = np.random.default_rng(seed)
    y = np.zeros(n)
    y[0] = c / (1 - phi)
    for i in range(1, n):
        y[i] = c + phi * y[i - 1] + r.normal()
    return y


def test_exact_series_recovers_the_coefficients():
    y = np.empty(30)
    y[0] = 1.0
    for i in range(1, 30):
        y[i] = 2.0 + 0.5 * y[i - 1]
    c, phi = fit_ar1(y)
    assert abs(c - 2.0) < 1e-9 and abs(phi - 0.5) < 1e-9, "without noise least squares recovers c and phi exactly: regress y[1:] on [1, y[:-1]]."


@pytest.mark.parametrize("seed", [2, 3, 4])
def test_noisy_series(seed):
    c, phi = fit_ar1(simulate(seed))
    assert abs(phi - 0.7) < 0.05, f"phi estimate {phi:.3f}, expected about 0.7."
    assert abs(c / (1 - phi) - 10) < 0.8, "the implied long-run mean should be near 10."
    assert isinstance(c, float) and isinstance(phi, float), "c and phi must be plain Python floats, for example float(...)."


def test_forecast_decays_towards_the_mean():
    f = forecast_ar1(2.0, 0.5, 10.0, 3)
    assert np.allclose(f, [7.0, 5.5, 4.75]), "step k = mean + phi^k * (last - mean), with mean = c / (1 - phi) = 4."
    long = forecast_ar1(3.0, 0.7, 14.0, 60)
    assert abs(long[-1] - 10) < 1e-6 and np.all(np.diff(long) < 0), "far ahead the forecast is the mean; it falls monotonically from above."
    below = forecast_ar1(3.0, 0.7, 6.0, 5)
    assert np.all(np.diff(below) > 0), "from below the mean it rises towards the mean."
    neg = forecast_ar1(0.0, -0.5, 8.0, 3)
    assert np.allclose(neg, [-4.0, 2.0, -1.0]), "a negative phi alternates around the mean."


def test_not_stationary():
    for phi in (1.0, -1.2):
        with pytest.raises(ValueError):
            forecast_ar1(1.0, phi, 5.0, 3)
