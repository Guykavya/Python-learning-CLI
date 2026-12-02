import numpy as np
import pytest

from solution import MLP


def ce_loss(z, y):
    m = z.max(axis=1, keepdims=True)
    log_p = z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
    return -np.mean(log_p[np.arange(len(y)), y])


def dlogits_of(z, y):
    e = np.exp(z - z.max(axis=1, keepdims=True))
    p = e / e.sum(axis=1, keepdims=True)
    return (p - np.eye(z.shape[1])[y]) / len(y)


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


def far_from_kinks(net, X, act):
    A = X
    for i, (W, b) in enumerate(zip(net.W, net.b)):
        Z = A @ W + b
        if i < len(net.W) - 1:
            if np.min(np.abs(Z)) <= 1e-3:
                return False
            A = np.maximum(Z, 0) if act == "relu" else np.tanh(Z)
    return True


def make_case(sizes, act, seed, n=7):
    """A network and a batch whose hidden pre-activations all satisfy |z| > 1e-3.

    Finite differences across the ReLU kink at 0 are meaningless, so the test tries data draws until none is close to 0.
    """
    for attempt in range(200):
        rng = np.random.default_rng(1000 * seed + attempt)
        X = rng.normal(size=(n, sizes[0]))
        y = rng.integers(0, sizes[-1], n)
        net = MLP(sizes, act=act, seed=seed)
        for W in net.W:                       # move away from the plain initialisation; zero biases become non-zero
            W += rng.normal(0, 0.1, W.shape)
        for b in net.b:
            b += rng.normal(0, 0.3, b.shape)
        if far_from_kinks(net, X, act):
            return net, X, y
    raise AssertionError("test data problem: no draw kept the pre-activations away from 0 (not your bug)")


def check(net, X, y):
    logits = net.forward(X)
    grads = net.backward(dlogits_of(logits, y))
    assert isinstance(grads, list) and len(grads) == 2 * len(net.W), (
        f"backward must return a list of {2 * len(net.W)} arrays [dW0, db0, dW1, db1, ...], got "
        f"{type(grads).__name__} of length {len(grads) if hasattr(grads, '__len__') else '?'}.")
    names = [f"{kind}{i}" for i in range(len(net.W)) for kind in ("dW", "db")]
    for name, p, g in zip(names, net.params(), grads):
        assert np.shape(g) == p.shape, (
            f"{name} has shape {np.shape(g)} but its parameter has shape {p.shape}. Every gradient has the shape of its "
            "parameter: dW = A_prev.T @ dZ, db = dZ.sum(axis=0). Check the order [dW0, db0, dW1, db1, ...] too.")
    for name, p, g in zip(names, net.params(), grads):
        n = numerical(lambda: ce_loss(net.forward(X), y), p)
        rel = float(np.max(np.abs(g - n) / np.maximum(np.abs(g) + np.abs(n), 1e-8)))
        hint = ("the bias gradient is the SUM of dZ over the batch (dlogits already holds the 1/N)" if name.startswith("db")
                else "dW = A_prev.T @ dZ, then dZ_prev = (dZ @ W.T) * act'(Z_prev): did you forget the activation derivative "
                     "or use the activation's OUTPUT instead of Z?")
        assert rel < 1e-6, f"{name}: relative error {rel:.2e} against finite differences (need < 1e-6). Hint: {hint}."


@pytest.mark.parametrize("seed", [0, 1, 2])
@pytest.mark.parametrize("act", ["tanh", "relu"])
def test_two_hidden_layers(act, seed):
    net, X, y = make_case([4, 6, 5, 3], act, seed)
    check(net, X, y)


@pytest.mark.parametrize("act", ["tanh", "relu"])
def test_no_hidden_layer_and_three_hidden_layers(act):
    net, X, y = make_case([5, 4], act, 0)
    check(net, X, y)
    net, X, y = make_case([3, 5, 4, 6, 2], act, 1)
    check(net, X, y)


def test_does_not_change_dlogits_or_weights():
    net, X, y = make_case([4, 6, 3], "tanh", 0)
    d = dlogits_of(net.forward(X), y)
    d_copy, W_copy = d.copy(), [W.copy() for W in net.W]
    net.backward(d)
    assert np.array_equal(d, d_copy), "backward changed the dlogits it was given: build new arrays (dZ = dZ @ W.T ...), not dZ *= ..."
    assert all(np.array_equal(a, b) for a, b in zip(net.W, W_copy)), "backward must only compute gradients, never change the weights."


def test_loss_and_grads_uses_backward():
    net, X, y = make_case([4, 6, 3], "relu", 2)
    loss, grads = net.loss_and_grads(X, y)
    assert np.isclose(loss, ce_loss(net.forward(X), y)), "loss_and_grads is given in the starter; do not change it."
    assert len(grads) == 4, "loss_and_grads returns backward's list: 4 arrays for a network with 2 layers."
