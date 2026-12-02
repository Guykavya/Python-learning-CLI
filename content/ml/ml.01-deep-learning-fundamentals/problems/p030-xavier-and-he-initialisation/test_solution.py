import math

import numpy as np
import pytest

from solution import init_weight


def relu(z):
    return np.maximum(z, 0.0)


def test_shape_and_source_of_randomness():
    W = init_weight(30, 20, "he", np.random.default_rng(0))
    assert isinstance(W, np.ndarray) and W.shape == (30, 20), "the matrix is (fan_in, fan_out): one column per output unit."
    W2 = init_weight(30, 20, "he", np.random.default_rng(0))
    assert np.array_equal(W, W2), "draw the numbers from the `rng` you are given, so the same generator gives the same matrix."
    assert abs(W.mean()) < 0.1, "the weights should be centred on 0 (rng.normal(0, std, ...))."


@pytest.mark.parametrize("rule, fan_in, fan_out, expected", [
    ("he", 1000, 1000, math.sqrt(2 / 1000)),
    ("xavier", 1000, 1000, math.sqrt(2 / 2000)),
    ("he", 500, 1500, math.sqrt(2 / 500)),
    ("xavier", 500, 1500, math.sqrt(2 / 2000)),
    ("small", 1000, 1000, 0.01),
])
def test_standard_deviation_matches_the_rule(rule, fan_in, fan_out, expected):
    W = init_weight(fan_in, fan_out, rule, np.random.default_rng(1))
    got = W.std()
    assert abs(got - expected) < 0.05 * expected, (
        f"{rule}: std {got:.5f}, expected {expected:.5f}. He uses Var = 2/fan_in, Xavier Var = 2/(fan_in + fan_out); "
        "remember that rng.normal takes the standard deviation (the square root), not the variance.")


def test_unknown_rule_raises():
    with pytest.raises(ValueError):
        init_weight(4, 4, "kaiming-ish", np.random.default_rng(0))


def rms_through_relu_layers(rule, depth=20, width=256, seed=0):
    rng = np.random.default_rng(seed)
    a = rng.normal(size=(512, width))
    out = []
    for _ in range(depth):
        a = relu(a @ init_weight(width, width, rule, rng))
        out.append(float(np.sqrt(np.mean(a ** 2))))
    return out


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_he_keeps_the_signal_alive_through_20_relu_layers(seed):
    rms = rms_through_relu_layers("he", seed=seed)
    assert all(0.5 <= r <= 2.0 for r in rms), (
        f"with He the size of the activations should stay near 1 at every layer; got {min(rms):.3g} to {max(rms):.3g}. "
        "Check that He uses fan_in (not fan_out) and the factor 2.")


def test_small_weights_make_the_signal_vanish():
    rms = rms_through_relu_layers("small")
    assert rms[-1] < 1e-10, "std 0.01 should shrink the signal to almost nothing after 20 layers: is 'small' really 0.01?"


def test_xavier_is_too_small_for_relu():
    rms = rms_through_relu_layers("xavier")
    assert 1e-5 < rms[-1] < 0.05, (
        "Xavier with fan_in = fan_out has Var = 1/n: ReLU halves the signal power each layer, so after 20 layers it "
        "should be about 1e-3. Check the Xavier formula.")
