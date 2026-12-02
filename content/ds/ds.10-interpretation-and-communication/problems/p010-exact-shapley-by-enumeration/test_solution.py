import numpy as np
import pytest

from solution import shapley_exact

import itertools
import math

import numpy as np


def exact_oracle(f, x, background):
    """Shapley values by averaging marginal contributions over ALL orderings of the features (the slow definition)."""
    x, B = np.asarray(x, float), np.asarray(background, float)
    d = len(x)

    def v(S):
        Z = B.copy()
        for j in S:
            Z[:, j] = x[j]
        return float(np.mean(f(Z)))

    phi = np.zeros(d)
    perms = list(itertools.permutations(range(d)))
    for order in perms:
        seen = []
        for j in order:
            phi[j] += v(seen + [j]) - v(seen)
            seen.append(j)
    return phi / len(perms), v([]), v(list(range(d)))


rng = np.random.default_rng(0)
B = rng.normal(size=(40, 4))
X0 = rng.normal(size=4)


def nonlinear(A):
    A = np.atleast_2d(A)
    return np.sin(A[:, 0]) + A[:, 1] * A[:, 2] + 0.5 * A[:, 0] ** 2          # feature 3 is never used


def test_the_hand_example():
    f = lambda A: 2 * A[:, 0] + A[:, 1] * A[:, 2]
    bg = np.array([[0.0, 0, 0], [2, 1, 0], [0, 2, 1], [2, 1, 3]])
    phi, base, fx = shapley_exact(f, np.array([1.0, 2, 3]), bg)
    assert np.allclose(phi, [0, 1.875, 2.875]) and base == 3.25 and fx == 8.0, f"expected phi [0, 1.875, 2.875], base 3.25, fx 8.0; got {phi}, {base}, {fx}."


def test_efficiency_the_contributions_add_up_to_prediction_minus_base():
    phi, base, fx = shapley_exact(nonlinear, X0, B)
    assert phi.sum() + base == pytest.approx(fx, abs=1e-9), "efficiency: the Shapley values must add up to f(x) minus the base value."
    assert fx == pytest.approx(float(nonlinear(X0)[0])) and base == pytest.approx(float(nonlinear(B).mean())), "fx = f(x) and base = the average prediction on the background."


def test_a_feature_the_model_never_uses_gets_zero():
    phi, _, _ = shapley_exact(nonlinear, X0, B)
    assert phi[3] == pytest.approx(0, abs=1e-12), "the dummy property: an unused feature receives no credit."


def test_linear_models_match_the_closed_form():
    w = np.array([2.0, -1.0, 0.5, 3.0])
    phi, _, _ = shapley_exact(lambda A: np.atleast_2d(A) @ w + 1.0, X0, B)
    assert np.allclose(phi, w * (X0 - B.mean(0)), atol=1e-10), "for a linear model phi_j = w_j (x_j - mean of the background)."


def test_symmetric_features_receive_equal_credit():
    f = lambda A: np.atleast_2d(A)[:, 0] * np.atleast_2d(A)[:, 1]
    x = np.array([2.0, 2.0, 0.0, 0.0])
    Bs = B.copy()
    Bs[:, 1] = Bs[:, 0]                                                       # symmetry is a property of the whole game: the background treats them alike too
    phi, _, _ = shapley_exact(f, x, Bs)
    assert phi[0] == pytest.approx(phi[1]), "an interaction between two interchangeable features is shared equally."


def test_equals_the_all_orderings_definition():
    phi, base, fx = shapley_exact(nonlinear, X0, B[:12])
    ref, rbase, rfx = exact_oracle(nonlinear, X0, B[:12])
    assert np.allclose(phi, ref, atol=1e-10) and base == pytest.approx(rbase) and fx == pytest.approx(rfx), "the formula with weights |S|!(d-|S|-1)!/d! is the average over all orderings."


def test_one_feature_and_six_features():
    phi, base, fx = shapley_exact(lambda A: 3 * A[:, 0] + 1, np.array([2.0]), np.array([[0.0], [1.0]]))
    assert np.allclose(phi, [3 * (2 - 0.5)]) and phi.shape == (1,), "with one feature, phi = f(x) - base."
    r = np.random.default_rng(3)
    f6 = lambda A: np.tanh(A @ np.arange(1.0, 7.0) / 5)
    p6, b6, x6 = shapley_exact(f6, r.normal(size=6), r.normal(size=(20, 6)))
    assert p6.shape == (6,) and p6.sum() + b6 == pytest.approx(x6, abs=1e-9), "with 6 features there must still be one value per feature, and base + the sum of phi must equal f(x) (efficiency)."
