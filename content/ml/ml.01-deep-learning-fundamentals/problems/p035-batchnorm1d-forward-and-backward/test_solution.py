import math

import numpy as np
import pytest

from solution import BatchNorm1d

X2 = np.array([[1.0, 2.0], [3.0, 6.0]])           # means [2, 4]; biased variances [1, 4]; unbiased [2, 8]


def numerical_grad(f, x, eps=1e-6):
    g = np.zeros_like(x)
    for idx in np.ndindex(*x.shape):
        old = x[idx]
        x[idx] = old + eps
        fp = f()
        x[idx] = old - eps
        fm = f()
        x[idx] = old
        g[idx] = (fp - fm) / (2 * eps)
    return g


def rel_error(a, b):
    return float(np.max(np.abs(a - b)) / max(np.max(np.abs(a)), np.max(np.abs(b)), 1e-12))


def test_training_output_is_standardised_per_feature():
    x = np.random.default_rng(0).normal(3.0, 2.0, (32, 6))
    out = BatchNorm1d(6).forward(x, train=True)
    assert out.shape == x.shape, "the output has the shape of the input."
    assert np.allclose(out.mean(0), 0, atol=1e-10), "each FEATURE (column) must have mean 0: take the mean over axis 0 (the batch)."
    assert np.allclose(out.std(0), 1, atol=1e-3), "each feature must have std 1: divide by sqrt(var + eps), with the biased variance x.var(0)."


def test_gamma_and_beta_rescale():
    x = np.random.default_rng(1).normal(3.0, 2.0, (32, 3))
    bn = BatchNorm1d(3)
    bn.gamma[:] = [2.0, 0.5, 1.0]
    bn.beta[:] = [1.0, -1.0, 0.0]
    out = bn.forward(x, train=True)
    assert np.allclose(out.mean(0), [1.0, -1.0, 0.0], atol=1e-10), "the output mean of each feature must be beta."
    assert np.allclose(out.std(0), [2.0, 0.5, 1.0], atol=1e-3), "the output std of each feature must be gamma: y = gamma * xhat + beta."


def test_running_statistics_after_one_step():
    bn = BatchNorm1d(2)
    out = bn.forward(X2, train=True)
    assert np.allclose(out, [[-1, -1], [1, 1]], atol=1e-4), "x = [[1, 2], [3, 6]] normalises to [[-1, -1], [1, 1]] (up to eps)."
    assert np.allclose(bn.running_mean, [0.2, 0.4]), (
        "running_mean = 0.9 * 0 + 0.1 * [2, 4] = [0.2, 0.4]. new = (1 - momentum) * old + momentum * batch mean.")
    assert np.allclose(bn.running_var, [1.1, 1.7]), (
        "running_var = 0.9 * 1 + 0.1 * UNBIASED variance [2, 8] = [1.1, 1.7]. The running estimate uses var * n / (n - 1), "
        "like PyTorch; the normalisation itself uses the biased variance.")


def test_momentum_is_used():
    bn = BatchNorm1d(2, momentum=0.5)
    bn.forward(X2, train=True)
    assert np.allclose(bn.running_mean, [1.0, 2.0]) and np.allclose(bn.running_var, [1.5, 4.5]), (
        "with momentum 0.5: running_mean = [1, 2], running_var = 0.5 * 1 + 0.5 * [2, 8] = [1.5, 4.5]. Use self.momentum.")


def test_evaluation_uses_running_statistics():
    bn = BatchNorm1d(2)
    bn.forward(X2, train=True)
    before = (bn.running_mean.copy(), bn.running_var.copy())
    out = bn.forward(np.array([[1.2, 2.4]]), train=False)
    expected = [[(1.2 - 0.2) / math.sqrt(1.1 + 1e-5), (2.4 - 0.4) / math.sqrt(1.7 + 1e-5)]]
    assert np.allclose(out, expected, atol=1e-10), (
        "in evaluation mode normalise with running_mean and running_var, not with the statistics of this batch "
        "(a batch of one row would give 0 / 0).")
    assert np.array_equal(bn.running_mean, before[0]) and np.array_equal(bn.running_var, before[1]), (
        "evaluation must not change the running statistics.")


def test_running_statistics_converge():
    x = np.random.default_rng(2).normal(5.0, 3.0, (64, 4))
    bn = BatchNorm1d(4)
    for _ in range(300):
        bn.forward(x, train=True)
    assert np.allclose(bn.running_mean, x.mean(0), atol=1e-6), "after many steps on the same batch the running mean equals its mean."
    assert np.allclose(bn.running_var, x.var(0) * 64 / 63, rtol=1e-6), "... and the running variance its UNBIASED variance."


def test_batch_of_one_in_training_raises():
    with pytest.raises(ValueError):
        BatchNorm1d(3).forward(np.ones((1, 3)), train=True)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_backward_matches_finite_differences(seed):
    r = np.random.default_rng(seed)
    x = r.normal(1.0, 2.0, (8, 5))
    up = r.normal(size=(8, 5))                         # an arbitrary upstream gradient: loss = sum(out * up)
    bn = BatchNorm1d(5)
    bn.gamma[:] = r.normal(1.0, 0.5, 5)
    bn.beta[:] = r.normal(0.0, 0.5, 5)
    bn.forward(x, train=True)
    dx = bn.backward(up)
    assert dx.shape == x.shape and bn.dgamma.shape == (5,) and bn.dbeta.shape == (5,), "dx has the shape of x; dgamma, dbeta one per feature."
    loss = lambda: float((bn.forward(x, train=True) * up).sum())
    assert rel_error(bn.dbeta, numerical_grad(loss, bn.beta)) < 1e-5, "dbeta = sum of dout over the batch."
    assert rel_error(bn.dgamma, numerical_grad(loss, bn.gamma)) < 1e-5, "dgamma = sum over the batch of dout * xhat."
    assert rel_error(dx, numerical_grad(loss, x)) < 1e-5, (
        "dx disagrees with finite differences. Every output depends on the batch mean and variance, so dx needs the coupling "
        "terms: dx = inv_std / N * (N * dxhat - sum(dxhat) - xhat * sum(dxhat * xhat)), with dxhat = dout * gamma.")


def test_params_and_grads_are_the_live_arrays():
    bn = BatchNorm1d(3)
    x = np.random.default_rng(3).normal(size=(4, 3))
    bn.forward(x, train=True)
    bn.backward(np.ones((4, 3)))
    assert bn.params()[0] is bn.gamma and bn.params()[1] is bn.beta, "params() returns [gamma, beta] themselves (an optimiser updates them in place)."
    assert np.allclose(bn.grads()[1], [4.0, 4.0, 4.0]), "grads() returns [dgamma, dbeta] from the last backward."
