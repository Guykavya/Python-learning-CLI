import warnings

import numpy as np
import pytest
from statsmodels.tsa.arima.model import ARIMA

from solution import best_order

pytestmark = pytest.mark.filterwarnings("ignore")
CANDIDATES = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (0, 0, 1)]


def ar2(seed, n=500):
    r = np.random.default_rng(seed)
    e = r.normal(size=n)
    z = np.zeros(n)
    for i in range(2, n):
        z[i] = 0.6 * z[i - 1] - 0.5 * z[i - 2] + e[i]
    return z


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_finds_the_true_order(seed):
    best, aics = best_order(ar2(seed), CANDIDATES)
    assert set(aics) == set(CANDIDATES), "one AIC per candidate order."
    assert best == (2, 0, 0), f"the data come from an AR(2): expected (2, 0, 0), got {best} (AICs {({k: round(v, 1) for k, v in aics.items()})})."


def test_aics_are_the_models_own_and_the_lowest_wins():
    y = ar2(3)
    best, aics = best_order(y, CANDIDATES)
    for o in CANDIDATES:
        assert abs(aics[o] - ARIMA(y, order=o, trend="n").fit().aic) < 1e-6, f"{o}: use ARIMA(y, order=order, trend='n').fit().aic."
    assert aics[best] == min(aics.values()), "best = the order with the lowest AIC."


def test_complexity_penalty_is_visible():
    y = ar2(0)
    _, aics = best_order(y, [(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)])
    assert aics[(1, 0, 0)] < aics[(0, 0, 0)] - 50, "adding the first AR term improves the fit a lot."
    assert abs(aics[(3, 0, 0)] - aics[(2, 0, 0)]) < 6, "the extra term of AR(3) adds almost no fit: the penalty keeps its AIC close to AR(2)'s (it does not win)."


def test_errors():
    with pytest.raises(ValueError):
        best_order(ar2(0), [])
    with pytest.raises(ValueError):
        best_order(ar2(0), [(1, 0, 0), (1, 1, 0)])
