import math

import numpy as np
import pytest
from sklearn.datasets import load_digits

from solution import (SGD, Adam, BatchNorm1d, Dropout, Linear, ReLU, Sequential, SoftmaxCrossEntropy, Tanh,
                      train)

rng0 = np.random.default_rng(0)
X = rng0.normal(size=(12, 6))
Y3 = rng0.integers(0, 3, 12)


# ---------------- helpers ----------------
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
    # floor 1e-4: a Linear bias right before batch norm has a true gradient of 0 (the mean is subtracted again),
    # and both sides are then rounding noise of about 1e-11
    return float(np.max(np.abs(a - b)) / max(np.max(np.abs(a)), np.max(np.abs(b)), 1e-4))


def check_model(model, X, y, tol):
    """Backprop gradients of every parameter and of the input against central differences."""
    loss_fn = SoftmaxCrossEntropy()
    _, d = loss_fn(model.forward(X, train=True), y)
    dx = model.backward(d)
    grads = [g.copy() for g in model.grads()]
    params = model.params()
    assert len(grads) == len(params), "grads() must return one gradient per entry of params(), in the same order."
    f = lambda: loss_fn(model.forward(X, train=True), y)[0]
    for k, (p, g) in enumerate(zip(params, grads)):
        assert g.shape == p.shape, f"gradient {k} has shape {g.shape}, its parameter {p.shape}."
        err = rel_error(g, numerical_grad(f, p))
        assert err < tol, f"gradient {k} (shape {p.shape}) disagrees with finite differences: relative error {err:.1e}."
    err = rel_error(dx, numerical_grad(f, X))
    assert err < tol, f"Sequential.backward must return d loss / d input; relative error {err:.1e}."


def digits_split(seed):
    Xd, yd = load_digits(return_X_y=True)
    Xd = Xd / 16.0
    order = np.random.default_rng(seed).permutation(len(yd))
    return Xd[order[:1400]], yd[order[:1400]], Xd[order[1400:]], yd[order[1400:]]


# ---------------- loss ----------------
def test_cross_entropy_value_and_gradient():
    logits = np.array([[2.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    loss, d = SoftmaxCrossEntropy()(logits, np.array([0, 2]))
    p0 = math.exp(2) / (math.exp(2) + 2)
    assert loss == pytest.approx((-math.log(p0) + math.log(3)) / 2, rel=1e-12), (
        "loss = mean of -log softmax(logits)[label]: row 1 gives -log(e^2/(e^2+2)), row 2 gives log 3.")
    assert np.allclose(d, np.array([[p0 - 1, (1 - p0) / 2, (1 - p0) / 2], [1 / 3, 1 / 3, -2 / 3]]) / 2), (
        "the gradient is (softmax - one_hot) / N. Did you forget the / N?")
    big, _ = SoftmaxCrossEntropy()(np.array([[1000.0, 0.0]]), np.array([1]))
    assert np.isfinite(big) and big == pytest.approx(1000.0), "use log-sum-exp with the row maximum subtracted: logits of 1000 must not overflow."


# ---------------- gradient checks per layer ----------------
def test_linear_and_tanh_gradients():
    m = Sequential(Linear(6, 8, rng=np.random.default_rng(1)), Tanh(), Linear(8, 3, rng=np.random.default_rng(2)))
    check_model(m, X.copy(), Y3, 1e-6)


def test_relu_gradients():
    m = Sequential(Linear(6, 8, rng=np.random.default_rng(3)), ReLU(), Linear(8, 3, rng=np.random.default_rng(2)))
    z = m.layers[0].forward(X)
    assert np.min(np.abs(z)) > 1e-3, "(test set-up: keep ReLU inputs away from the kink at 0)"
    check_model(m, X.copy(), Y3, 1e-6)


def test_batchnorm_gradients():
    bn = BatchNorm1d(8)
    bn.gamma[:] = np.random.default_rng(3).normal(1.0, 0.3, 8)
    m = Sequential(Linear(6, 8, rng=np.random.default_rng(1)), bn, Tanh(), Linear(8, 3, rng=np.random.default_rng(2)))
    check_model(m, X.copy(), Y3, 1e-5)


def test_linear_init_rules():
    W = Linear(400, 300, init="he", rng=np.random.default_rng(0)).W
    assert W.shape == (400, 300) and abs(W.std() - math.sqrt(2 / 400)) < 0.05 * math.sqrt(2 / 400), "He: std sqrt(2 / fan_in)."
    W = Linear(400, 300, init="small", rng=np.random.default_rng(0)).W
    assert abs(W.std() - 0.01) < 0.0005, "'small' means std 0.01."
    assert np.array_equal(Linear(3, 2).b, np.zeros(2)), "biases start at zero."


# ---------------- train / eval behaviour ----------------
def test_dropout_train_and_eval():
    d = Dropout(0.5, seed=1)
    x = np.full((400, 500), 3.0)
    out = d.forward(x, train=True)
    assert abs(np.mean(out == 0) - 0.5) < 0.01 and abs(out.mean() - 3.0) < 0.03, (
        "inverted dropout: zero with probability p, scale the survivors by 1/(1-p) so the mean stays 3.0.")
    assert np.array_equal(d.backward(np.ones_like(x)), out / 3.0), "backward multiplies by the same scaled mask."
    assert np.array_equal(d.forward(x, train=False), x), "evaluation mode returns the input unchanged."
    assert np.array_equal(d.backward(np.ones_like(x)), np.ones_like(x)), "after an evaluation forward, backward passes dout through."


def test_batchnorm_train_and_eval():
    bn = BatchNorm1d(2)
    out = bn.forward(np.array([[1.0, 2.0], [3.0, 6.0]]), train=True)
    assert np.allclose(out, [[-1, -1], [1, 1]], atol=1e-4), "training mode normalises with the batch mean and (biased) variance."
    assert np.allclose(bn.running_mean, [0.2, 0.4]) and np.allclose(bn.running_var, [1.1, 1.7]), (
        "running stats: 0.9 * old + 0.1 * batch value, with the UNBIASED variance for running_var.")
    ev = bn.forward(np.array([[1.2, 2.4]]), train=False)
    assert np.allclose(ev, [[1.0 / math.sqrt(1.1 + 1e-5), 2.0 / math.sqrt(1.7 + 1e-5)]]), "evaluation uses the running statistics."


# ---------------- optimisers ----------------
def test_sgd_momentum_by_hand():
    w = np.array([1.0])
    obj = w
    opt = SGD([w], lr=0.1, momentum=0.9)
    seen = []
    for _ in range(3):
        opt.step([2 * w])                                 # f(w) = w^2
        seen.append(float(w[0]))
    assert w is obj, "step must update the parameter arrays in place (p -= ...), not rebind them."
    assert np.allclose(seen, [0.8, 0.46, 0.062]), (
        f"got {seen}. v = momentum * v + g; w -= lr * v: v = 2, 3.4, 3.98, so w = 0.8, 0.46, 0.062.")


def test_weight_decay_shrinks_weights_not_biases():
    w, b = np.ones((3, 3)), np.ones(3)
    SGD([w, b], lr=0.1, weight_decay=0.5).step([np.zeros((3, 3)), np.zeros(3)])
    assert np.allclose(w, 0.95) and np.allclose(b, 1.0), (
        "decoupled weight decay: p -= lr * wd * p for weight matrices (ndim >= 2) only; biases are not decayed.")


def test_adam_matches_a_slow_version():
    r = np.random.default_rng(1)
    p = r.normal(size=(3, 2))
    q = [float(v) for v in p.ravel()]
    m, v = [0.0] * 6, [0.0] * 6
    opt = Adam([p], lr=0.01)
    for t in range(1, 21):
        g = r.normal(size=(3, 2))
        opt.step([g.copy()])
        for i, gi in enumerate(g.ravel()):
            m[i] = 0.9 * m[i] + 0.1 * gi
            v[i] = 0.999 * v[i] + 0.001 * gi * gi
            q[i] -= 0.01 * (m[i] / (1 - 0.9 ** t)) / ((v[i] / (1 - 0.999 ** t)) ** 0.5 + 1e-8)
    assert np.allclose(p.ravel(), q, atol=1e-12), (
        "Adam disagrees with a step-by-step version over 20 steps: check the bias correction with the step count t (from 1) "
        "and eps outside the square root.")


# ---------------- whole-library tests (chapter section 13.3) ----------------
def test_initial_loss_is_ln_10():
    Xtr, ytr, _, _ = digits_split(0)
    rng = np.random.default_rng(0)
    m = Sequential(Linear(64, 32, init="small", rng=rng), Tanh(), Linear(32, 10, init="small", rng=rng))
    loss, _ = SoftmaxCrossEntropy()(m.forward(Xtr, train=False), ytr)
    assert loss == pytest.approx(math.log(10), abs=0.05), (
        f"a freshly initialised classifier with small weights should start at ln 10 = 2.303, got {loss:.3f}.")


def test_can_overfit_one_batch():
    Xtr, ytr, _, _ = digits_split(0)
    rng = np.random.default_rng(0)
    m = Sequential(Linear(64, 64, rng=rng), ReLU(), Linear(64, 10, rng=rng))
    h = train(m, SoftmaxCrossEntropy(), Adam(m.params(), lr=1e-2), Xtr[:32], ytr[:32], epochs=150, batch_size=32)
    assert len(h["train_loss"]) == 150, "history['train_loss'] has one entry per epoch."
    assert h["train_loss"][-1] < 0.01, (
        f"loss {h['train_loss'][-1]:.4f} on one batch of 32 after 150 Adam steps: if it cannot be memorised there is a bug "
        "in forward, backward or the update.")


def test_the_same_seed_gives_identical_results():
    Xtr, ytr, _, _ = digits_split(0)

    def run(seed):
        rng = np.random.default_rng(1)
        m = Sequential(Linear(64, 16, rng=rng), ReLU(), Dropout(0.2, seed=5), Linear(16, 10, rng=rng))
        train(m, SoftmaxCrossEntropy(), Adam(m.params(), lr=1e-2), Xtr[:200], ytr[:200], epochs=3, batch_size=16, seed=seed)
        return m.params()

    a, b, c = run(7), run(7), run(8)
    assert all(np.array_equal(p, q) for p, q in zip(a, b)), "the same seed must give identical weights: shuffle with default_rng(seed)."
    assert not all(np.array_equal(p, q) for p, q in zip(a, c)), "a different seed must shuffle differently."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_digits_accuracy(seed):
    Xtr, ytr, Xte, yte = digits_split(seed)
    rng = np.random.default_rng(seed)
    m = Sequential(Linear(64, 64, rng=rng), BatchNorm1d(64), ReLU(), Dropout(0.2, seed=seed), Linear(64, 10, rng=rng))
    h = train(m, SoftmaxCrossEntropy(), Adam(m.params(), lr=3e-3), Xtr, ytr, epochs=15, batch_size=32, seed=seed,
              X_val=Xte, y_val=yte)
    assert len(h["val_acc"]) == 15 and len(h["val_loss"]) == 15, "with X_val given, record val_loss and val_acc every epoch."
    acc = float(np.mean(m.predict(Xte) == yte))
    assert acc == pytest.approx(h["val_acc"][-1]), "val_acc must be measured in evaluation mode (predict uses train=False)."
    assert acc >= 0.90, (
        f"test accuracy {acc:.3f} on the digits is below 0.90 (the reference reaches 0.97-0.99). Run the gradient checks "
        "above first; then check that predict() uses evaluation mode (dropout off, running statistics).")
