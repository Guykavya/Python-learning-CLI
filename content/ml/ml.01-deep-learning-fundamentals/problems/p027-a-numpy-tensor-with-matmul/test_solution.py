import numpy as np
import pytest

from solution import Tensor


# ---- the hand-written MLP of p020 (chapter 6.4), used as the referee ---------------------------
def ce_loss(z, y):
    m = z.max(axis=1, keepdims=True)
    log_p = z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
    return -np.mean(log_p[np.arange(len(y)), y])


def mlp_loss_and_grads(Ws, bs, X, y):
    """ReLU MLP with softmax cross-entropy; returns (loss, [dW0, db0, dW1, db1, ...])."""
    A, Z = [X], []
    for i, (W, b) in enumerate(zip(Ws, bs)):
        Zi = A[-1] @ W + b
        Z.append(Zi)
        A.append(Zi if i == len(Ws) - 1 else np.maximum(Zi, 0))
    logits = A[-1]
    e = np.exp(logits - logits.max(axis=1, keepdims=True))
    dZ = (e / e.sum(axis=1, keepdims=True) - np.eye(logits.shape[1])[y]) / len(y)
    grads = []
    for i in reversed(range(len(Ws))):
        grads += [dZ.sum(0), A[i].T @ dZ]
        if i > 0:
            dZ = (dZ @ Ws[i].T) * (Z[i - 1] > 0)
    grads.reverse()
    return ce_loss(logits, y), grads, Z


def make_weights(sizes, seed):
    """Weights and a batch whose hidden pre-activations stay away from the ReLU kink (|z| > 1e-3)."""
    for attempt in range(200):
        rng = np.random.default_rng(1000 * seed + attempt)
        Ws = [rng.normal(0, np.sqrt(2 / a), (a, b)) for a, b in zip(sizes[:-1], sizes[1:])]
        bs = [rng.normal(0, 0.3, b) for b in sizes[1:]]
        X = rng.normal(size=(6, sizes[0]))
        y = rng.integers(0, sizes[-1], 6)
        _, _, Z = mlp_loss_and_grads(Ws, bs, X, y)
        if all(np.min(np.abs(z)) > 1e-3 for z in Z[:-1]):
            return Ws, bs, X, y
    raise AssertionError("test data problem: no draw kept the pre-activations away from 0 (not your bug)")


@pytest.mark.parametrize("seed", [0, 1, 2])
@pytest.mark.parametrize("sizes", [[5, 4, 3], [4, 6, 5, 3]], ids=["one hidden", "two hidden"])
def test_same_gradients_as_the_hand_written_mlp(sizes, seed):
    Ws, bs, X, y = make_weights(sizes, seed)
    loss_ref, grads_ref, _ = mlp_loss_and_grads(Ws, bs, X, y)
    Wt = [Tensor(W.copy()) for W in Ws]
    bt = [Tensor(b.copy()) for b in bs]
    h = Tensor(X, requires_grad=False)
    for i in range(len(Ws)):
        h = h @ Wt[i] + bt[i]
        if i < len(Ws) - 1:
            h = h.relu()
    loss = h.cross_entropy(y)
    assert np.shape(loss.data) == () and float(loss.data) == pytest.approx(loss_ref, rel=1e-12), (
        f"loss {loss.data} differs from the hand-written MLP's {loss_ref}: cross_entropy is the MEAN of -log_softmax at the labels.")
    loss.backward()
    names = [f"{k}{i}" for i in range(len(Ws)) for k in ("W", "b")]
    mine = [t.grad for pair in zip(Wt, bt) for t in pair]
    for name, g, ref in zip(names, mine, grads_ref):
        hint = {"W": "for out = A @ B: dA = out.grad @ B.T and dB = A.T @ out.grad",
                "b": "the bias gradient comes through + and unbroadcast (given); check cross_entropy's (softmax - one_hot) / N"}[name[0]]
        assert np.allclose(g, ref, rtol=1e-10, atol=1e-12), (
            f"d{name} differs from the hand-written backprop by {np.max(np.abs(g - ref)):.2e}. Hint: {hint}; "
            "relu passes the gradient only where its INPUT was > 0.")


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


def test_matmul_sum_by_finite_differences():
    rng = np.random.default_rng(7)
    A, B = Tensor(rng.normal(size=(3, 4))), Tensor(rng.normal(size=(4, 2)))
    C = Tensor(rng.normal(size=(2, 5)))
    out = ((A @ B) @ C).sum()
    assert np.shape(out.data) == (), f"sum() must return a Tensor of shape (), got {np.shape(out.data)}."
    out.backward()
    for name, t in [("A (3, 4)", A), ("B (4, 2)", B), ("C (2, 5)", C)]:
        num = numerical(lambda: float(((A @ B) @ C).sum().data), t.data)
        assert t.grad.shape == t.data.shape, f"grad of {name} has shape {t.grad.shape}: a transpose is in the wrong place."
        assert np.allclose(t.grad, num, rtol=1e-6, atol=1e-8), (
            f"grad of {name} differs from finite differences. For out = A @ B: A.grad += out.grad @ B.T, B.grad += A.T @ out.grad; "
            "sum() sends ones * out.grad back to every entry.")


def test_a_weight_used_twice_accumulates():
    rng = np.random.default_rng(3)
    X = Tensor(rng.normal(size=(4, 3)), requires_grad=False)
    W = Tensor(rng.normal(size=(3, 3)))
    out = ((X @ W) @ W).sum()              # W is used twice
    out.backward()
    num = numerical(lambda: float(((X @ W) @ W).sum().data), W.data)
    assert np.allclose(W.grad, num, rtol=1e-6, atol=1e-8), (
        "W is used in two matrix products: both must ADD to W.grad (+=). With = one contribution is lost.")


def test_relu_and_cross_entropy_alone():
    z = Tensor(np.array([[1.5, -0.5, 0.2], [-2.0, 0.7, 3.0]]))
    r = z.relu()
    assert np.array_equal(r.data, [[1.5, 0.0, 0.2], [0.0, 0.7, 3.0]]), "relu must zero the negative entries."
    r.sum().backward()
    assert np.array_equal(z.grad, [[1, 0, 1], [0, 1, 1]]), "relu's gradient is 1 where the input was > 0 and 0 elsewhere."
    logits = Tensor(np.array([[1000.0, 0.0], [0.0, 1000.0]]))
    loss = logits.cross_entropy(np.array([0, 0]))
    assert np.isfinite(loss.data) and float(loss.data) == pytest.approx(500.0), (
        "logits of 1000 must not overflow: use log_softmax (given), not log(softmax). The loss here is (0 + 1000) / 2 = 500.")
    loss.backward()
    assert np.allclose(logits.grad, [[0.0, 0.0], [-0.5, 0.5]]), (
        "the fused gradient is (softmax - one_hot) / N: here [[0, 0], [-0.5, 0.5]].")
