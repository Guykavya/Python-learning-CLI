import numpy as np
import pytest

from solution import adam_first_step, adam_run


def slow_adam(w0, grad_fn, lr, steps, l2=0.0, wd=0.0, b1=0.9, b2=0.999, eps=1e-8):
    """Element by element, written out in plain Python floats."""
    w = [float(x) for x in w0]
    m = [0.0] * len(w)
    v = [0.0] * len(w)
    for t in range(1, steps + 1):
        g = [float(x) for x in grad_fn(np.array(w))]
        for i in range(len(w)):
            gi = g[i] + l2 * w[i]
            m[i] = b1 * m[i] + (1 - b1) * gi
            v[i] = b2 * v[i] + (1 - b2) * gi * gi
            mh = m[i] / (1 - b1 ** t)
            vh = v[i] / (1 - b2 ** t)
            w[i] = w[i] - lr * mh / (vh ** 0.5 + eps) - lr * wd * w[i]
    return np.array(w)


W0 = np.array([2.0, -1.0, 0.5])
G = np.array([10.0, 0.01, 1.0])


def test_first_step_with_l2_in_the_gradient():
    got = adam_first_step(W0, G + 0.1 * W0, lr=0.01)
    assert np.allclose(got, [1.99, -0.99, 0.49], atol=1e-8), (
        "L2 in the loss: the gradient becomes [10.2, -0.09, 1.05]. Adam's first step is lr * m_hat / sqrt(v_hat), which is "
        "lr * sign(g) here, so every weight moves by 0.01: expected [1.99, -0.99, 0.49]. Did you forget the bias correction?")


def test_first_step_with_decoupled_decay():
    got = adam_first_step(W0, G, lr=0.01, wd_decoupled=0.1)
    assert np.allclose(got, [1.988, -1.009, 0.4895], atol=1e-8), (
        "decoupled decay subtracts lr * wd * w AFTER the Adam step: 2 - 0.01 - 0.002 = 1.988, -1 - 0.01 + 0.001 = -1.009, "
        "0.5 - 0.01 - 0.0005 = 0.4895.")


def test_zero_loss_gradient_shows_the_difference():
    w = np.array([4.0, -4.0])
    l2 = adam_first_step(w, np.zeros(2) + 0.1 * w, lr=0.01)
    dec = adam_first_step(w, np.zeros(2), lr=0.01, wd_decoupled=0.1)
    assert np.allclose(l2, [3.99, -3.99], atol=1e-8), (
        "with L2 the gradient is 0.1 * w = [0.4, -0.4]; Adam normalises it to its sign, so each weight moves by a full lr.")
    assert np.allclose(dec, [3.996, -3.996], atol=1e-8), (
        "with a zero loss gradient the Adam part is 0 (0 / (0 + eps)); only the decay lr * wd * w = 0.004 remains. "
        "Is eps in the denominator, outside the square root?")


def test_first_step_does_not_change_the_input():
    w = W0.copy()
    adam_first_step(w, G, lr=0.01, wd_decoupled=0.1)
    assert np.array_equal(w, W0), "return a new array; do not update w in place in adam_first_step."


def test_eps_matters_for_tiny_gradients():
    got = adam_first_step(np.array([1.0]), np.array([1e-10]), lr=0.1)
    assert np.allclose(got, [1.0 - 0.1 * 1e-10 / (1e-10 + 1e-8)], rtol=0, atol=1e-12), (
        "for a gradient of 1e-10 the step is lr * g / (|g| + eps), about 0.001, not a full lr: add eps after the square root.")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_run_matches_a_slow_version(seed):
    r = np.random.default_rng(seed)
    A = r.normal(size=(4, 4))
    A = A @ A.T + np.eye(4)
    target = r.normal(size=4)
    grad_fn = lambda w: A @ (w - target)
    w0 = r.normal(size=4)
    keep = w0.copy()
    for l2, wd in [(0.0, 0.0), (0.05, 0.0), (0.0, 0.05), (0.02, 0.03)]:
        got = adam_run(w0, grad_fn, lr=0.05, steps=50, l2=l2, wd=wd)
        exp = slow_adam(w0, grad_fn, lr=0.05, steps=50, l2=l2, wd=wd)
        assert np.allclose(got, exp, rtol=0, atol=1e-12), (
            f"adam_run(l2={l2}, wd={wd}) differs from a step-by-step Adam. Check the bias correction uses the step number t "
            "starting at 1, that l2 * w is added to the gradient BEFORE m and v, and that wd * w is subtracted outside them.")
    assert np.array_equal(w0, keep), "adam_run must work on a copy of w0, not change the caller's array."



def test_decoupled_decay_with_no_loss_is_exponential():
    w0 = np.array([10.0, 1.0])
    got = adam_run(w0, lambda w: np.zeros_like(w), lr=0.01, steps=20, wd=0.1)
    assert np.allclose(got, w0 * (1 - 0.01 * 0.1) ** 20, rtol=1e-12), (
        "with no loss gradient decoupled decay multiplies w by (1 - lr * wd) each step: every weight shrinks by the same SHARE.")


def test_l2_decay_is_swallowed_by_a_large_gradient():
    """The decay part = run with decay - run without. Weight 0 has a large loss gradient, weight 1 none."""
    w0 = np.array([3.0, 3.0])
    grad_fn = lambda w: np.array([100.0, 0.0])
    base = adam_run(w0, grad_fn, lr=0.01, steps=20)
    l2_part = adam_run(w0, grad_fn, lr=0.01, steps=20, l2=0.1) - base
    wd_part = adam_run(w0, grad_fn, lr=0.01, steps=20, wd=0.1) - base
    assert abs(l2_part[0]) < 1e-3 and l2_part[1] < -0.1, (
        "with L2 inside Adam the decay of a weight with a large gradient almost vanishes (it is divided by sqrt(v)), while a "
        "weight with no gradient is pushed by about lr per step. Check that l2 * w is added to g before m and v.")
    assert wd_part[0] < -0.03 and abs(wd_part[0] / wd_part[1] - 1) < 0.1, (
        "decoupled decay should shrink both weights by about lr * wd * w per step (same starting value), whatever their "
        "gradients: subtract lr * wd * w outside the Adam rescaling.")
