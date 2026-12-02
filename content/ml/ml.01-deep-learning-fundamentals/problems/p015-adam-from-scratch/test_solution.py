import numpy as np
import pytest

from solution import Adam


def slow_adam(params, grad_list, lr, betas, eps, wd):
    """An obvious, slow version: plain Python dicts, one entry per (array, index)."""
    b1, b2 = betas
    state = {}
    vals = {(k, idx): float(p[idx]) for k, p in enumerate(params) for idx in np.ndindex(p.shape)}
    for t, grads in enumerate(grad_list, start=1):
        for (k, idx), w in list(vals.items()):
            g = float(grads[k][idx])
            m, v = state.get((k, idx), (0.0, 0.0))
            m = b1 * m + (1 - b1) * g
            v = b2 * v + (1 - b2) * g * g
            state[(k, idx)] = (m, v)
            mhat, vhat = m / (1 - b1 ** t), v / (1 - b2 ** t)
            vals[(k, idx)] = w - lr * (mhat / (vhat ** 0.5 + eps) + wd * w)
    out = [np.zeros(p.shape) for p in params]
    for (k, idx), w in vals.items():
        out[k][idx] = w
    return out


def make_run(seed, steps=50):
    rng = np.random.default_rng(seed)
    params = [rng.normal(size=(3, 2)), rng.normal(size=4), rng.normal(size=(2, 2, 2))]
    grad_list = [[rng.normal(size=p.shape) * s for p, s in zip(params, (1.0, 0.01, 5.0))] for _ in range(steps)]
    return params, grad_list


def test_two_steps_from_the_statement():
    w = np.array([1.0])
    opt = Adam([w], lr=0.1)
    opt.step([np.array([0.5])])
    assert w[0] == pytest.approx(0.9, abs=1e-6), (
        f"after one step w should be 0.9, got {w[0]}. The first Adam step is about lr: did you apply the bias correction "
        "m / (1 - b1**t) and v / (1 - b2**t) with t = 1?")
    opt.step([np.array([0.25])])
    expected = slow_adam([np.array([1.0])], [[np.array([0.5])], [np.array([0.25])]], 0.1, (0.9, 0.999), 1e-8, 0.0)[0][0]
    assert w[0] == pytest.approx(expected, abs=1e-12), (
        f"after two steps w should be {expected:.6f}, got {w[0]:.6f}. Do m and v carry over from step 1, and is t now 2?")


@pytest.mark.parametrize("wd", [0.0, 0.05])
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_matches_the_slow_version_over_50_steps(seed, wd):
    params, grad_list = make_run(seed)
    expected = slow_adam([p.copy() for p in params], grad_list, 0.01, (0.9, 0.999), 1e-8, wd)
    opt = Adam(params, lr=0.01, betas=(0.9, 0.999), eps=1e-8, weight_decay=wd)
    for grads in grad_list:
        opt.step(grads)
    for k, (got, exp) in enumerate(zip(params, expected)):
        assert np.allclose(got, exp, rtol=0, atol=1e-12), (
            f"parameter array {k} (shape {exp.shape}) differs from the slow Adam by {np.max(np.abs(got - exp)):.2e} after 50 steps. "
            "Common causes: t increased once per ARRAY instead of once per step() call; m and v shared between arrays; "
            "weight decay added to the gradient instead of to the step; eps inside the square root.")


def test_betas_and_eps_are_used():
    params, grad_list = make_run(3, steps=10)
    expected = slow_adam([p.copy() for p in params], grad_list, 0.05, (0.5, 0.9), 1e-3, 0.0)
    opt = Adam(params, lr=0.05, betas=(0.5, 0.9), eps=1e-3)
    for grads in grad_list:
        opt.step(grads)
    for got, exp in zip(params, expected):
        assert np.allclose(got, exp, rtol=0, atol=1e-12), (
            "with betas=(0.5, 0.9) and eps=1e-3 the result differs: use the betas and eps passed in, not the defaults 0.9/0.999/1e-8.")


def test_updates_the_callers_arrays_in_place():
    w, b = np.ones((2, 3)), np.zeros(3)
    ids = (id(w), id(b))
    opt = Adam([w, b], lr=0.1)
    opt.step([np.full((2, 3), 2.0), np.full(3, -1.0)])
    assert np.allclose(w, 0.9) and np.allclose(b, 0.1), (
        "the arrays the caller passed in did not change. Update them in place (p -= ...), do not rebind "
        "self.params[i] = p - ... (that makes a new array the caller never sees).")
    assert (id(opt.params[0]), id(opt.params[1])) == ids, "self.params must still hold the caller's own array objects."


def test_decoupled_weight_decay_with_zero_gradient():
    w = np.array([2.0, -4.0])
    opt = Adam([w], lr=0.1, weight_decay=0.5)
    for _ in range(3):
        opt.step([np.zeros(2)])
    assert np.allclose(w, np.array([2.0, -4.0]) * 0.95 ** 3, rtol=0, atol=1e-12), (
        f"with a zero gradient each step must shrink w by (1 - lr*wd) = 0.95; got {w.tolist()}. If you added wd*w to the "
        "gradient (L2), Adam rescales it to a step of about lr whatever the size of w: that is not decoupled decay.")


def test_no_decay_by_default():
    w = np.array([3.0])
    Adam([w], lr=0.1).step([np.zeros(1)])
    assert w[0] == 3.0, "with weight_decay=0 and a zero gradient, w must not move."
