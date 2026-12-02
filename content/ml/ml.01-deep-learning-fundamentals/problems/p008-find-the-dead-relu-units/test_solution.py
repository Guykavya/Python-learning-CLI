import numpy as np

from solution import dead_units


def relu_layer(N, d_in, units, bias, seed):
    r = np.random.default_rng(seed)
    X = r.normal(size=(N, d_in))
    W = r.normal(0, 0.5, (d_in, units))
    return np.maximum(X @ W + bias, 0.0)


def test_hand_example():
    H = np.array([[0, 1, 0], [0, 0, 2], [0, 3, 0], [0, 0, 0]], dtype=float)
    got = dead_units(H)
    assert got != 0.75, (
        "got 0.75 = the share of zero ENTRIES. A unit is dead only if it is zero for EVERY example: check whole columns.")
    assert got != 0.25, (
        "got 0.25 = the share of ROWS that are all zero. Units are columns (axis=0 runs over the examples).")
    assert abs(got - 1 / 3) < 1e-12, f"column 0 is the only dead unit of 3, so the answer is 1/3, got {got}."


def test_bias_minus_ten_kills_every_unit():
    H = relu_layer(500, 4, 8, bias=-10.0, seed=0)
    got = dead_units(H)
    assert got == 1.0, f"with bias -10 every pre-activation is negative, so all 8 units are dead: expected 1.0, got {got}."


def test_healthy_layer_has_no_dead_units():
    H = relu_layer(500, 4, 8, bias=0.0, seed=1)
    assert np.mean(H == 0) > 0.3, "test set-up: about half the entries of a healthy ReLU layer are 0"
    got = dead_units(H)
    assert got == 0.0, (
        f"a healthy layer is zero on about half the examples, but every unit fires on some: expected 0.0, got {got}. "
        "A unit is dead only if it is zero for EVERY example.")


def test_half_the_units_dead():
    r = np.random.default_rng(2)
    X = r.normal(size=(300, 5))
    W = r.normal(0, 0.5, (5, 6))
    b = np.array([0.0, -10.0, 0.1, -10.0, -0.1, -10.0])
    H = np.maximum(X @ W + b, 0.0)
    got = dead_units(H)
    assert abs(got - 0.5) < 1e-12, f"units 1, 3 and 5 have bias -10, so 3 of 6 are dead: expected 0.5, got {got}."


def test_returns_a_float():
    got = dead_units(np.zeros((3, 4)))
    assert isinstance(got, float), f"return a Python float (use float(...)), got {type(got).__name__}."
    assert got == 1.0, "an all-zero layer has every unit dead: 1.0."
