import numpy as np
import pytest

from solution import backward, forward, init_params, loss_and_grads, train


def numerical(f, p, eps=1e-6):
    g = np.zeros_like(p)
    for idx in np.ndindex(p.shape):
        old = p[idx]
        p[idx] = old + eps
        lp = f()
        p[idx] = old - eps
        lm = f()
        p[idx] = old
        g[idx] = (lp - lm) / (2 * eps)
    return g


def ce(logits, y):
    m = logits.max(axis=1, keepdims=True)
    log_p = logits - m - np.log(np.exp(logits - m).sum(axis=1, keepdims=True))
    return -np.mean(log_p[np.arange(len(y)), y])


def make_case(seed, n=8):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    y = rng.integers(0, 4, n)
    params = init_params(3, 5, 4, seed=seed)
    for k in params:
        params[k] += rng.normal(0, 0.2, params[k].shape)       # non-zero biases, so every path matters
    return X, y, params


def rel_err(a, n):
    return float(np.max(np.abs(a - n) / np.maximum(np.abs(a) + np.abs(n), 1e-3)))


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_every_gradient_matches_finite_differences(seed):
    X, y, params = make_case(seed)
    _, grads = loss_and_grads(X, y, params)
    for k in ["W1", "W2", "b2", "b1"]:
        n = numerical(lambda: ce(forward(X, params)[0], y), params[k])
        err = rel_err(grads[k], n)
        if k.startswith("b"):
            ratio = float(np.sum(n * grads[k]) / max(np.sum(grads[k] ** 2), 1e-30))
            assert err < 1e-6, (
                f"{k}: relative error {err:.2e}; the numerical gradient is about {ratio:.2f} times yours (batch size N = {len(X)}). "
                "dlogits is already divided by N for the mean loss, so the bias gradient must SUM dZ over the batch, not average it.")
        else:
            assert err < 1e-6, f"{k}: relative error {err:.2e}. The weight gradients were right in the given code: leave them as they were."


def test_batch_of_one_hides_the_bug():
    X, y, params = make_case(3, n=1)
    _, grads = loss_and_grads(X, y, params)
    n = numerical(lambda: ce(forward(X, params)[0], y), params["b1"])
    assert rel_err(grads["b1"], n) < 1e-6, (
        "with N = 1 the sum and the mean are the same: the bias gradient must match here. Did you change something else?")


def test_backward_is_pure_and_shapes_match():
    X, y, params = make_case(4)
    logits, cache = forward(X, params)
    d = np.ones_like(logits) / len(X)
    d_copy = d.copy()
    grads = backward(d, cache, params)
    assert np.array_equal(d, d_copy), "backward must not change the dlogits it receives."
    for k in params:
        assert grads[k].shape == params[k].shape, f"grads['{k}'] has shape {grads[k].shape}, expected {params[k].shape}."
    assert np.allclose(grads["b2"], np.ones(4)), (
        "with dlogits = 1/N everywhere, d(b2) is the sum over N rows of 1/N = 1 per output, not 1/N.")


def test_training_still_lowers_the_loss():
    X, y, params = make_case(5, n=16)
    losses = train(X, y, params, lr=0.5, steps=150)
    assert losses[-1] < losses[0], "after fixing the bias gradient, plain gradient descent must still lower the loss."
