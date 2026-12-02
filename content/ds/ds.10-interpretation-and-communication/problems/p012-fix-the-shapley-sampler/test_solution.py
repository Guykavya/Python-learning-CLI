import numpy as np
import pytest

from solution import shapley_sampling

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


r0 = np.random.default_rng(0)
B = r0.normal(size=(40, 4))
X0 = r0.normal(size=4)


def nonlinear(A):
    A = np.atleast_2d(A)
    return np.sin(A[:, 0]) + A[:, 1] * A[:, 2] + 0.5 * A[:, 0] ** 2


EXACT = exact_oracle(nonlinear, X0, B)[0]


def err(m, seed):
    return float(np.max(np.abs(shapley_sampling(nonlinear, X0, B, m=m, seed=seed) - EXACT)))


def test_shape_and_reproducibility():
    a = shapley_sampling(nonlinear, X0, B, m=300, seed=4)
    assert a.shape == (4,) and np.array_equal(a, shapley_sampling(nonlinear, X0, B, m=300, seed=4)), "same seed, same result."
    assert not np.array_equal(a, shapley_sampling(nonlinear, X0, B, m=300, seed=5)), "a different seed must draw different random permutations and give a different estimate."


def test_a_different_background_row_for_each_walk():
    # the model depends on the background only through feature 0; if only one background row is used the answer is biased
    f = lambda A: A[:, 0] + 0.0 * A[:, 1]
    bg = np.column_stack([np.linspace(-3, 3, 40), np.zeros(40)])
    est = shapley_sampling(f, np.array([1.0, 0.0]), bg, m=4000, seed=0)
    assert abs(est[0] - (1.0 - bg[:, 0].mean())) < 0.1, f"phi_0 should be x0 minus the AVERAGE background value (about 1.0), got {est[0]:.2f}: draw a random background row for every walk."


def test_a_fresh_ordering_for_each_walk():
    # an interaction f = x0 * x1: the credit is shared only if both orders occur
    f = lambda A: A[:, 0] * A[:, 1]
    est = shapley_sampling(f, np.array([2.0, 2.0]), np.zeros((5, 2)), m=2000, seed=1)
    assert abs(est[0] - 2.0) < 0.25 and abs(est[1] - 2.0) < 0.25, f"the product 2*2 = 4 is shared equally between two symmetric features (2 and 2); got {est}: use a new random order for each walk."


def test_converges_to_the_exact_values_like_one_over_root_m():
    small = np.mean([err(200, s) for s in range(6)])
    big = np.mean([err(3200, s) for s in range(6)])
    assert big < 0.6 * small, f"16 times more walks should cut the error to about a quarter: {small:.3f} -> {big:.3f}."
    assert big < 0.12, f"with 3,200 walks the largest error should be small, got {big:.3f}."
    phi = shapley_sampling(nonlinear, X0, B, m=20000, seed=1)
    assert np.max(np.abs(phi - EXACT)) < 0.05, "with 20,000 walks the estimate should be close to the exact values."
