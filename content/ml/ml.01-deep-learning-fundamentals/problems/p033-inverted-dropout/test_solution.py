import numpy as np
import pytest

from solution import Dropout


@pytest.mark.parametrize("p, seed", [(0.2, 1), (0.5, 2), (0.8, 3)])
def test_training_mode_keeps_the_mean(p, seed):
    x = np.full((400, 1000), 3.0)
    out = Dropout(p, seed=seed).forward(x, train=True)
    assert out.shape == x.shape, "the output must have the shape of the input."
    zero_share = float(np.mean(out == 0))
    assert abs(zero_share - p) < 0.01, f"about {p:.0%} of the values should be zero, got {zero_share:.1%}. Drop with probability p, not 1 - p."
    assert abs(out.mean() - 3.0) < 0.03, (
        f"mean {out.mean():.4f}, expected 3.0 within 1%: scale the survivors by 1/(1 - p) (INVERTED dropout), not by (1 - p).")
    assert np.allclose(out[out != 0], 3.0 / (1 - p)), "every surviving value must be x / (1 - p) exactly."


def test_backward_uses_the_same_mask():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(50, 40)) + 5.0                  # no zeros in x, so a zero in the output means "dropped"
    d = Dropout(0.4, seed=7)
    out = d.forward(x, train=True)
    dout = rng.normal(size=x.shape)
    dx = d.backward(dout)
    dropped = out == 0
    assert np.all(dx[dropped] == 0), "the gradient of a dropped unit must be 0: multiply dout by the mask from forward."
    assert np.allclose(dx[~dropped], dout[~dropped] / 0.6), (
        "the gradient of a kept unit is dout / (1 - p): backward multiplies by the same scaled mask as forward. "
        "Do NOT draw a new mask in backward.")


def test_backward_follows_the_latest_forward():
    x = np.ones((20, 30))
    d = Dropout(0.5, seed=1)
    d.forward(x, train=True)
    out2 = d.forward(x, train=True)
    dx = d.backward(np.ones_like(x))
    assert np.array_equal(dx, out2), "backward must use the mask of the LAST forward call (store it on self)."


def test_new_mask_on_every_call_and_seed_repeats():
    x = np.ones((10, 10))
    d = Dropout(0.5, seed=4)
    a, b = d.forward(x), d.forward(x)
    assert not np.array_equal(a, b), "each training forward needs a new random mask; reuse the generator, do not rebuild it."
    c = Dropout(0.5, seed=4).forward(x)
    assert np.array_equal(a, c), "the same seed must give the same first mask: make the generator once, in __init__."


def test_evaluation_mode_is_the_identity():
    x = np.random.default_rng(0).normal(size=(6, 5))
    d = Dropout(0.5, seed=0)
    d.forward(x, train=True)
    out = d.forward(x, train=False)
    assert np.array_equal(out, x), "in evaluation mode dropout does nothing: no zeros and no scaling."
    dout = np.ones_like(x)
    assert np.array_equal(d.backward(dout), dout), (
        "after an evaluation forward, backward must pass dout through unchanged (forget the training mask).")


def test_p_zero_is_the_identity_and_input_is_untouched():
    x = np.random.default_rng(1).normal(size=(6, 5))
    keep = x.copy()
    out = Dropout(0.0, seed=0).forward(x, train=True)
    assert np.array_equal(out, x), "with p = 0 nothing is dropped and the scale 1/(1 - 0) is 1."
    Dropout(0.5, seed=0).forward(x, train=True)
    assert np.array_equal(x, keep), "do not change the input array in place; return x * mask."


@pytest.mark.parametrize("p", [1.0, -0.1, 1.5])
def test_invalid_p_raises(p):
    with pytest.raises(ValueError):
        Dropout(p)
