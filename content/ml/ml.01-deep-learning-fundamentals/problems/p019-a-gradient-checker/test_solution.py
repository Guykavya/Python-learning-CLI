import numpy as np
import pytest

from solution import grad_check


def quad_problem():
    A = np.array([[1.0, 2.0], [3.0, 4.0]])
    W = np.array([[0.5, -1.0], [2.0, 0.25]])
    return A, W


def tiny_net(seed):
    """A 3-4-2 tanh network with squared error; returns params and a correct f()."""
    rng = np.random.default_rng(seed)
    X, Y = rng.normal(size=(5, 3)), rng.normal(size=(5, 2))
    W1, b1, W2, b2 = rng.normal(size=(3, 4)), rng.normal(size=4), rng.normal(size=(4, 2)), rng.normal(size=2)
    params = [W1, b1, W2, b2]

    def f():
        a1 = np.tanh(X @ W1 + b1)
        out = a1 @ W2 + b2
        loss = 0.5 * np.mean(np.sum((out - Y) ** 2, axis=1))
        d_out = (out - Y) / len(X)
        dz1 = (d_out @ W2.T) * (1 - a1 ** 2)
        return float(loss), [X.T @ dz1, dz1.sum(0), a1.T @ d_out, d_out.sum(0)]

    return params, f


def test_statement_example():
    A, W = quad_problem()
    good = grad_check(lambda: (float(np.sum(A * W ** 2)), [2 * A * W]), [W])
    assert isinstance(good, float), f"return a Python float, got {type(good).__name__}."
    assert good < 1e-6, f"a correct gradient gave relative error {good:.2e}; expected < 1e-6. Use (L(+eps) - L(-eps)) / (2*eps)."
    bad = grad_check(lambda: (float(np.sum(A * W ** 2)), [A * W]), [W])
    assert bad == pytest.approx(1 / 3, rel=1e-5), (
        f"with the factor 2 missing the error is |a - 2a| / (a + 2a) = 1/3, got {bad}. "
        "Is the relative error |a - n| / max(|a| + |n|, 1e-12), and do you return the MAXIMUM over entries?")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_correct_network_gradients_pass(seed):
    params, f = tiny_net(seed)
    err = grad_check(f, params)
    assert err < 1e-6, f"correct gradients of a small tanh network gave {err:.2e}; expected < 1e-6. Check the central difference."


@pytest.mark.parametrize("which", [0, 1, 2, 3])
def test_a_planted_bug_in_any_array_is_caught(which):
    params, f = tiny_net(0)

    def f_bad():
        loss, grads = f()
        grads = [g.copy() for g in grads]
        grads[which].flat[-1] *= 1.5            # only the LAST entry of one array is wrong
        return loss, grads

    err = grad_check(f_bad, params)
    assert err > 1e-3, (
        f"a wrong last entry in parameter array {which} was not caught (error {err:.2e}). "
        "Check every entry of every array, not just the first array or the first entry.")


def test_params_are_restored_exactly():
    params, f = tiny_net(1)
    params[0][...] = params[0] + 0.1                     # values whose +eps/-eps round trip is not exact
    before = [p.copy() for p in params]
    ids = [id(p) for p in params]
    grad_check(f, params)
    for k, (p, b) in enumerate(zip(params, before)):
        assert np.array_equal(p, b), (
            f"parameter array {k} changed after the check (max change {np.max(np.abs(p - b)):.1e}). Save the old value "
            "and assign it back: adding and subtracting eps leaves a tiny drift.")
    assert [id(p) for p in params] == ids, "nudge the caller's arrays in place; do not replace them with copies."


def test_three_d_array_and_unused_parameter():
    rng = np.random.default_rng(4)
    T = rng.normal(size=(2, 3, 2))
    U = rng.normal(size=3)                                # does not affect the loss: both gradients are exactly 0
    f = lambda: (float(np.sum(np.sin(T))), [np.cos(T), np.zeros(3)])
    err = grad_check(f, [T, U])
    assert np.isfinite(err) and err < 1e-6, (
        f"got {err}: a 3-D array must be checked entry by entry (np.ndindex or np.nditer), and an unused parameter "
        "(a = n = 0) must give 0, not nan: divide by max(|a| + |n|, 1e-12).")


def test_eps_is_used():
    A, W = quad_problem()
    calls = []

    def f():
        calls.append(W.copy())
        return float(np.sum(A * W ** 2)), [2 * A * W]

    grad_check(f, [W], eps=1e-3)
    moved = max(float(np.max(np.abs(c - W))) for c in calls)
    assert moved == pytest.approx(1e-3, rel=1e-6), f"with eps=1e-3 each entry must be moved by 1e-3, saw {moved:.1e}."
    assert len(calls) == 1 + 2 * W.size, (
        f"f() was called {len(calls)} times; expected 1 + 2 per entry = {1 + 2 * W.size} (once for the analytic gradients).")
