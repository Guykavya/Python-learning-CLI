import numpy as np
import pytest

from solution import huber, huber_grad

EPS = 1e-6


def numerical(pred, y, delta):
    pred = np.asarray(pred, dtype=float).copy()
    g = np.zeros_like(pred)
    for i in range(len(pred)):
        old = pred[i]
        pred[i] = old + EPS; fp = huber(pred, y, delta)
        pred[i] = old - EPS; fm = huber(pred, y, delta)
        pred[i] = old
        g[i] = (fp - fm) / (2 * EPS)
    return g


def test_chapter_value():
    errors = np.array([0.1, -0.3, 0.2, 0.0, 8.0])
    got = huber(errors, np.zeros(5))
    assert abs(got - 1.614) > 1e-6, "got 1.614: the large-error piece is delta * (|e| - 0.5 * delta), you left out the - 0.5 * delta."
    assert abs(got - 1.514) < 1e-12, f"the chapter's errors give (0.005 + 0.045 + 0.02 + 0 + 7.5) / 5 = 1.514, got {got}."


def test_small_errors_equal_half_mse():
    r = np.random.default_rng(0)
    pred, y = r.uniform(-0.5, 0.5, 20), np.zeros(20)
    assert abs(huber(pred, y) - 0.5 * np.mean(pred ** 2)) < 1e-12, "for |e| <= delta the Huber loss is 0.5 * e**2, the same as half the MSE."


def test_continuous_at_delta():
    for delta in [1.0, 2.0]:
        below = huber(np.array([delta - 1e-9]), np.array([0.0]), delta)
        above = huber(np.array([delta + 1e-9]), np.array([0.0]), delta)
        assert abs(below - above) < 1e-8, (
            f"the loss jumps at |e| = delta = {delta}: {below} vs {above}. Both pieces must equal 0.5 * delta**2 there.")


@pytest.mark.parametrize("seed, delta", [(0, 1.0), (1, 0.5), (2, 2.0)])
def test_gradient_matches_finite_differences(seed, delta):
    r = np.random.default_rng(seed)
    pred = r.normal(0, 3, 12); y = r.normal(0, 1, 12)
    assert np.all(np.abs(np.abs(pred - y) - delta) > 1e-3), "test set-up: stay away from the joint |e| = delta"
    got = np.asarray(huber_grad(pred, y, delta), dtype=float)
    num = numerical(pred, y, delta)
    assert got.shape == (12,), f"the gradient has one entry per prediction, shape (12,), got {got.shape}."
    if np.allclose(got, 12 * num, atol=1e-6):
        raise AssertionError("your gradient is N = 12 times too large: the loss is a MEAN, so divide by N.")
    err = float(np.max(np.abs(got - num)))
    assert err < 1e-7, (
        f"gradient differs from finite differences by {err:.2e}: it is e/N where |e| <= delta and delta*sign(e)/N elsewhere.")


def test_outlier_gradient_is_bounded():
    pred = np.array([0.1, -0.2, 0.3, 100.0]); y = np.zeros(4); N = 4
    g_h = np.asarray(huber_grad(pred, y, 1.0), dtype=float)
    g_mse = (pred - y) / N
    assert np.max(np.abs(g_h)) <= 1.0 / N + 1e-12, (
        f"with an outlier of 100 the Huber gradient must stay within delta / N = 0.25, got max {np.max(np.abs(g_h))}. "
        "Clip the error to [-delta, delta] before dividing by N.")
    assert np.isclose(g_h[3], 0.25), "the outlier's Huber gradient is delta / N = 0.25."
    assert np.allclose(g_h[:3], g_mse[:3]), "for the three small errors Huber and MSE give the same gradient e / N."
    assert g_mse[3] / g_h[3] == pytest.approx(100.0), "(set-up) the MSE gradient at the outlier is 100 times the Huber one"


def test_negative_errors_are_treated_like_positive_ones():
    pos = huber(np.array([8.0, 0.5]), np.zeros(2))
    neg = huber(np.array([-8.0, -0.5]), np.zeros(2))
    assert abs(pos - neg) < 1e-12, (
        f"errors +8 and -8 must cost the same, got {pos} and {neg}: compare |e| with delta, not e.")
    g = np.asarray(huber_grad(np.array([-100.0, 100.0, -0.5]), np.zeros(3)), dtype=float)
    assert np.allclose(g, [-1 / 3, 1 / 3, -0.5 / 3]), (
        f"expected [-1/3, 1/3, -0.5/3] (delta = 1, N = 3), got {g}: a large NEGATIVE error is clipped to -delta.")


def test_inputs_not_changed():
    pred = np.array([0.5, 3.0]); y = np.array([0.0, 1.0]); p0, y0 = pred.copy(), y.copy()
    huber(pred, y); huber_grad(pred, y)
    assert np.array_equal(pred, p0) and np.array_equal(y, y0), "huber or huber_grad changed pred or y in place."
