import numpy as np
import pytest

from solution import SGD


def run_square(lr, momentum, steps=3):
    w = np.array([1.0])
    opt = SGD([w], lr=lr, momentum=momentum)
    path = []
    for _ in range(steps):
        opt.step([2 * w])                 # gradient of f(w) = w**2, computed from the CURRENT w
        path.append(float(w[0]))
    return path


def test_three_momentum_steps_by_hand():
    path = run_square(0.1, 0.9)
    assert path[0] != 1.0, "w did not move: step(grads) must change the parameter array (did _update return zeros?)."
    assert abs(path[0] - 0.98) > 1e-9, (
        "step 1 gave 0.98: you used v = 0.9*v + 0.1*g (an average, Adam's first moment). SGD momentum is v = momentum*v + g.")
    assert abs(path[0] - 0.8) < 1e-12, f"step 1: v = 2.0, w = 1 - 0.1*2 = 0.8; got {path[0]}."
    assert abs(path[1] - 0.46) < 1e-12, (
        f"step 2: v = 0.9*2.0 + 1.6 = 3.4, w = 0.8 - 0.34 = 0.46; got {path[1]}. Keep the velocity between steps.")
    assert abs(path[2] - 0.062) < 1e-12, f"step 3: v = 0.9*3.4 + 0.92 = 3.98, w = 0.46 - 0.398 = 0.062; got {path[2]}."


def test_momentum_zero_is_plain_sgd():
    path = run_square(0.1, 0.0)
    assert np.allclose(path, [0.8, 0.64, 0.512], atol=1e-12), f"with momentum=0 each step is w -= lr*g: 0.8, 0.64, 0.512; got {path}."
    r = np.random.default_rng(0)
    a = r.normal(size=(3, 2)); a0 = a.copy()
    g = r.normal(size=(3, 2))
    SGD([a], lr=0.05).step([g])
    assert np.allclose(a, a0 - 0.05 * g, atol=1e-15), "the default momentum is 0: one step must give p - lr*g."


def test_updates_the_same_arrays_in_place():
    W = np.ones((2, 3)); b = np.zeros(3)
    params = [W, b]
    opt = SGD(params, lr=0.1)
    opt.step([np.ones((2, 3)), np.ones(3)])
    assert opt.params[0] is W and opt.params[1] is b, (
        "the optimiser replaced the arrays in its list: never rebind self.params[i]; the network still holds the old arrays.")
    assert np.allclose(W, 0.9) and np.allclose(b, -0.1), (
        "the caller's arrays W and b did not change: update them in place (p -= ...), not with p = p - ...")


def test_one_velocity_per_parameter():
    W = np.zeros((2, 2)); b = np.zeros(2)
    opt = SGD([W, b], lr=1.0, momentum=0.5)
    gW, gb = np.full((2, 2), 1.0), np.full(2, 10.0)
    opt.step([gW, gb]); opt.step([gW, gb])
    # W: v = 1, then 1.5 -> W = -2.5;  b: v = 10, then 15 -> b = -25
    assert np.allclose(W, -2.5), (
        f"W should be -2.5 after two steps, got {W.ravel()}. Each parameter needs its OWN velocity array (shape of that parameter).")
    assert np.allclose(b, -25.0), f"b should be -25 after two steps, got {b}. Did the velocities of W and b get mixed or shared?"


def test_gradients_are_not_changed():
    w = np.array([1.0, -2.0]); g = np.array([0.5, 0.5]); g0 = g.copy()
    opt = SGD([w], lr=0.1, momentum=0.9)
    opt.step([g]); opt.step([g])
    assert np.array_equal(g, g0), "step changed the gradient array the caller passed in: store v as a new array (v = mu*v + g)."


@pytest.mark.parametrize("momentum", [0.0, 0.5, 0.9])
def test_converges_on_a_bowl(momentum):
    w = np.array([3.0, -4.0])
    opt = SGD([w], lr=0.05, momentum=momentum)
    for _ in range(300):
        opt.step([2 * w])
    assert np.all(np.abs(w) < 1e-3), f"on f(w) = |w|^2 SGD with momentum {momentum} should reach 0 within 300 steps, got {w}."
