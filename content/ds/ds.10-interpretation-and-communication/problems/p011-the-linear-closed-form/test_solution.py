import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression

from solution import linear_shap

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


def test_hand_example():
    out = linear_shap([2, -1, 0.5], [3, 1, 4], [1, 1, 2])
    assert isinstance(out, np.ndarray) and np.allclose(out, [4.0, 0.0, 1.0]), "phi_j = w_j * (x_j - mean_j)."


def test_matches_exact_enumeration_on_the_log_odds_of_a_logistic_model():
    r = np.random.default_rng(0)
    X = np.column_stack([r.normal(3, 2, 800), r.normal(0, 0.5, 800), r.normal(10, 5, 800), r.normal(size=800)])
    y = (r.random(800) < 1 / (1 + np.exp(-(0.5 * X[:, 0] - 2 * X[:, 1] + 0.1 * X[:, 2] - 2)))).astype(int)
    m = LogisticRegression(max_iter=2000, C=1e3).fit(X, y)
    bg = X[:40]
    f = lambda A: m.decision_function(A)
    for i in (0, 1, 2):
        phi_oracle, base, fx = exact_oracle(f, X[100 + i], bg)
        phi = linear_shap(m.coef_[0], X[100 + i], bg.mean(axis=0))
        assert np.allclose(phi, phi_oracle, atol=1e-10), f"on the log-odds the closed form equals the exact values: {phi} vs {phi_oracle}"
        assert phi.sum() + base == pytest.approx(fx, abs=1e-9), "efficiency: the values add up to log-odds(x) minus the base log-odds."


def test_a_feature_at_its_background_mean_gets_zero_and_the_sign_follows_the_weight():
    phi = linear_shap(np.array([1.0, -1.0]), np.array([5.0, 5.0]), np.array([5.0, 3.0]))
    assert phi[0] == 0.0 and phi[1] == -2.0, "no deviation from the average means no credit; a negative weight with a higher value pushes the score down."
