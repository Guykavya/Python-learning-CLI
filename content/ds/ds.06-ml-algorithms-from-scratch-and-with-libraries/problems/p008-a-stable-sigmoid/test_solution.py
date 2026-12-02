import numpy as np
from scipy import special

from solution import sigmoid


def strict(z):
    with np.errstate(over="raise", invalid="raise"):
        return sigmoid(z)


def test_values():
    assert abs(float(strict(0.0)) - 0.5) < 1e-15, "sigmoid(0) = 0.5."
    z = np.linspace(-30, 30, 121)
    assert np.allclose(strict(z), special.expit(z), rtol=1e-12, atol=1e-300), "values must equal 1 / (1 + exp(-z))."


def test_no_overflow_at_the_extremes():
    out = strict(np.array([-1000.0, -710.0, 710.0, 1000.0]))
    assert out[-1] == 1.0 and out[0] >= 0.0 and out[0] < 1e-300, "sigmoid(-1000) is 0 and sigmoid(1000) is 1, without computing exp(1000)."


def test_symmetry_and_range():
    z = np.random.default_rng(0).normal(0, 20, 500)
    s = strict(z)
    assert np.allclose(strict(-z), 1 - s, atol=1e-15), "sigma(-z) must equal 1 - sigma(z)."
    assert np.all((s >= 0) & (s <= 1)), "a probability lies between 0 and 1."


def test_shapes():
    z = np.arange(-6.0, 6.0).reshape(3, 4)
    assert strict(z).shape == (3, 4), "keep the input shape (2-D in, 2-D out)."
    assert np.ndim(strict(2.0)) == 0 or np.shape(strict(2.0)) == (), "a scalar in gives a scalar (0-dimensional) out."
