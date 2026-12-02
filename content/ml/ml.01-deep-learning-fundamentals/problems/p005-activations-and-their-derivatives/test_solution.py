import numpy as np
import pytest

from solution import d_leaky_relu, d_relu, d_sigmoid, d_tanh, leaky_relu, relu, sigmoid, tanh

POINTS = np.linspace(-6, 6, 50)          # 50 points, none of them exactly 0 (the ReLU kink)
EPS = 1e-6


def numerical(f, z):
    return (f(z + EPS) - f(z - EPS)) / (2 * EPS)


def test_known_values():
    assert np.allclose(sigmoid(np.array([0.0, 2.0])), [0.5, 0.8807970779778823]), "sigmoid(0) = 0.5 and sigmoid(2) = 0.8808: 1 / (1 + exp(-z))."
    assert np.allclose(tanh(np.array([0.0, 1.0])), [0.0, 0.7615941559557649]), "tanh(0) = 0 and tanh(1) = 0.7616."
    assert np.allclose(relu(np.array([-2.0, 0.0, 3.0])), [0.0, 0.0, 3.0]), "relu keeps positive values and turns negative ones into 0."
    assert np.allclose(leaky_relu(np.array([-2.0, 3.0])), [-0.02, 3.0]), "leaky_relu(-2) = 0.01 * -2 = -0.02: multiply, do not replace by alpha."
    assert np.allclose(leaky_relu(np.array([-2.0]), alpha=0.2), [-0.4]), "leaky_relu must use its alpha argument, not a fixed 0.01."


def test_derivative_values_and_the_kink():
    assert np.allclose(d_sigmoid(np.array([0.0])), [0.25]), "the sigmoid derivative peaks at 0.25 at z = 0: s * (1 - s)."
    assert np.allclose(d_tanh(np.array([0.0])), [1.0]), "the tanh derivative is 1 at z = 0: 1 - tanh(z)**2."
    assert np.allclose(d_relu(np.array([-1.0, 0.0, 2.0])), [0.0, 0.0, 1.0]), "d_relu is 1 where z > 0 and 0 elsewhere, INCLUDING z = 0."
    assert np.allclose(d_leaky_relu(np.array([-1.0, 0.0, 2.0])), [0.01, 0.01, 1.0]), "d_leaky_relu is alpha where z <= 0 (not 0, that is plain ReLU)."
    assert np.allclose(d_leaky_relu(np.array([-1.0]), alpha=0.2), [0.2]), "d_leaky_relu must use its alpha argument."


@pytest.mark.parametrize("name, f, d", [
    ("sigmoid", sigmoid, d_sigmoid),
    ("tanh", tanh, d_tanh),
    ("relu", relu, d_relu),
    ("leaky_relu", leaky_relu, d_leaky_relu),
])
def test_derivative_matches_finite_differences(name, f, d):
    num = numerical(f, POINTS)
    got = d(POINTS)
    err = float(np.max(np.abs(got - num)))
    assert err < 1e-7, (
        f"d_{name} differs from the finite-difference slope of {name} by {err:.2e}. "
        "Check the formula: the derivative of the function as YOU wrote it.")


def test_sigmoid_does_not_overflow():
    z = np.array([-1000.0, -50.0, 0.0, 50.0, 1000.0])
    try:
        with np.errstate(over="raise"):
            s = sigmoid(z)
            ds = d_sigmoid(z)
    except FloatingPointError:
        pytest.fail("sigmoid overflowed: exp(1000) is computed for z = -1000. Use exp(z) / (1 + exp(z)) where z < 0.")
    assert np.all(np.isfinite(s)) and np.all(np.isfinite(ds)), "sigmoid gave nan or inf for large |z|."
    assert s[0] == 0.0 and s[-1] == 1.0, "sigmoid(-1000) is 0.0 and sigmoid(1000) is 1.0 in float64."
    assert abs(s[2] - 0.5) < 1e-15, "sigmoid(0) must still be exactly 0.5."


def test_shapes_and_int_input():
    z = np.arange(-3, 3).reshape(2, 3)                 # an INT array
    for name, f in [("sigmoid", sigmoid), ("tanh", tanh), ("relu", relu), ("leaky_relu", leaky_relu),
                    ("d_sigmoid", d_sigmoid), ("d_tanh", d_tanh), ("d_relu", d_relu), ("d_leaky_relu", d_leaky_relu)]:
        out = np.asarray(f(z))
        assert out.shape == (2, 3), f"{name} must keep the shape (2, 3), got {out.shape}."
        assert out.dtype.kind == "f", (
            f"{name} returned dtype {out.dtype} for an int input: an empty_like(z) or zeros_like(z) of ints truncates "
            "0.27 to 0. Convert with np.asarray(z, dtype=float) first.")
    assert np.allclose(sigmoid(z), 1 / (1 + np.exp(-z.astype(float)))), "sigmoid on an int array is wrong: work in floats."
