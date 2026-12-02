import numpy as np
import pytest

from solution import ce_grad

EPS = 1e-6


def mean_ce(z, y):
    m = z.max(axis=1, keepdims=True)
    log_p = z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
    return -np.mean(log_p[np.arange(len(y)), y])


def numerical_grad(z, y):
    z = z.copy()
    g = np.zeros_like(z)
    for idx in np.ndindex(*z.shape):
        old = z[idx]
        z[idx] = old + EPS; fp = mean_ce(z, y)
        z[idx] = old - EPS; fm = mean_ce(z, y)
        z[idx] = old
        g[idx] = (fp - fm) / (2 * EPS)
    return g


def test_hand_examples():
    g1 = ce_grad(np.array([[0.0, np.log(3.0)]]), np.array([1]))
    assert np.shape(g1) == (1, 2), f"the gradient has the shape of z, (1, 2); got {np.shape(g1)}."
    assert np.allclose(g1, [[0.25, -0.25]], atol=1e-12), (
        f"softmax = [0.25, 0.75] minus one_hot = [0, 1] gives [0.25, -0.25]; got {g1}. Subtract 1 at the TRUE class only.")
    g2 = ce_grad(np.array([[0.0, np.log(3.0)], [0.0, 0.0]]), np.array([1, 0]))
    assert not np.allclose(g2, [[0.25, -0.25], [-0.5, 0.5]], atol=1e-12), (
        "you returned softmax - one_hot without dividing by N = 2. The loss is the MEAN over the batch, so each row's gradient is / N.")
    assert np.allclose(g2, [[0.125, -0.125], [-0.25, 0.25]], atol=1e-12), f"expected [[0.125, -0.125], [-0.25, 0.25]], got {g2}."


@pytest.mark.parametrize("seed, N, C", [(0, 6, 4), (1, 10, 3), (2, 3, 7)])
def test_matches_finite_differences(seed, N, C):
    r = np.random.default_rng(seed)
    z = r.normal(0, 2, size=(N, C)); y = r.integers(0, C, N)
    got = np.asarray(ce_grad(z.copy(), y), dtype=float)
    num = numerical_grad(z, y)
    assert got.shape == (N, C), f"gradient shape must be {(N, C)}, got {got.shape}."
    if np.allclose(got, N * num, atol=1e-6):
        raise AssertionError(f"your gradient is exactly N = {N} times too large: divide (softmax - one_hot) by N, the mean loss has a 1/N.")
    err = float(np.max(np.abs(got - num)))
    assert err < 1e-8, f"largest difference from the finite-difference gradient is {err:.2e}: check softmax (rows) and the one-hot (y[i] in row i)."


def test_rows_sum_to_zero_and_stable():
    z = np.array([[1000.0, 0.0, -1000.0], [5.0, 1001.0, 3.0]])
    g = np.asarray(ce_grad(z, np.array([2, 1])), dtype=float)
    assert np.all(np.isfinite(g)), "large logits gave nan: subtract each row's maximum before exp."
    assert np.allclose(g.sum(axis=1), 0.0, atol=1e-12), "each row of the gradient sums to 0 (probabilities sum to 1, the one-hot sums to 1)."
    assert np.allclose(g, [[0.5, 0.0, -0.5], [0.0, 0.0, 0.0]], atol=1e-12), (
        "row 0 is confident and wrong (gradient [1, 0, -1] / 2); row 1 is confident and right (gradient ~0).")


def test_does_not_change_z():
    z = np.array([[0.5, -1.0, 2.0]]); z0 = z.copy()
    ce_grad(z, np.array([0]))
    assert np.array_equal(z, z0), "ce_grad changed z in place: work on a new array (softmax output) before subtracting the one-hot."
