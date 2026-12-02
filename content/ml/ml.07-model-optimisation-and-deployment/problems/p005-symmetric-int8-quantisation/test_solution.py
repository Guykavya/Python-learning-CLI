import numpy as np

from solution import dequantise, quantise_symmetric


def test_the_chapter_example():
    v = np.array([-0.30, -0.05, 0.00, 0.12, 0.45], dtype=np.float32)
    q, scale = quantise_symmetric(v)
    assert abs(scale - 0.45 / 127) < 1e-9, "scale = largest |value| / 127 = 0.45 / 127 for 8 bits."
    assert q.tolist() == [-85, -14, 0, 34, 127], "q = round(value / scale): the biggest value must become exactly 127 and -0.30 must become -85."
    assert q.dtype == np.int8, "Return an int8 array (astype(np.int8))."


def test_error_is_at_most_half_a_step():
    rng = np.random.default_rng(0)
    v = rng.normal(0, 0.2, 1000).astype(np.float32)
    q, scale = quantise_symmetric(v)
    err = np.abs(dequantise(q, scale) - v).max()
    assert err <= scale / 2 + 1e-6, f"Rounding to the nearest multiple of the scale can be wrong by at most scale / 2 = {scale / 2:.5f}; yours is {err:.5f}. Did you use floor or int instead of round?"


def test_zero_stays_zero_and_the_sign_is_kept():
    q, scale = quantise_symmetric(np.array([-2.0, 0.0, 1.0, 2.0]))
    assert q[1] == 0, "0.0 must map to the integer 0 (that is what 'symmetric' means: no offset)."
    assert q[0] == -127 and q[3] == 127, "+-2.0 are the largest magnitudes, so they map to -127 and +127."


def test_fewer_bits_means_a_smaller_range_and_a_bigger_step():
    v = np.linspace(-1, 1, 101)
    q8, s8 = quantise_symmetric(v, 8)
    q4, s4 = quantise_symmetric(v, 4)
    assert q4.max() == 7 and q4.min() == -7, "4 bits give qmax = 2**(4-1) - 1 = 7, so the integers lie in [-7, 7]."
    assert s4 > 10 * s8, "The step for 4 bits (1/7) is 18 times the step for 8 bits (1/127)."


def test_all_zero_input_does_not_divide_by_zero():
    q, scale = quantise_symmetric(np.zeros(5))
    assert scale > 0 and np.isfinite(scale), "An all-zero array has peak 0: use a scale of 1.0 instead of dividing by zero."
    assert q.tolist() == [0] * 5, "All zeros stay zeros."
    assert np.array_equal(dequantise(q, scale), np.zeros(5, dtype=np.float32)), "dequantise of zeros is zeros."


def test_the_input_is_not_modified():
    v = np.array([0.5, -1.0, 0.25])
    before = v.copy()
    quantise_symmetric(v)
    assert np.array_equal(v, before), "Do not change the caller's array (no in-place operations)."


def test_dequantise_returns_float32():
    q = np.array([-127, 0, 127], dtype=np.int8)
    r = dequantise(q, 0.01)
    assert r.dtype == np.float32, "dequantise returns float32 (q.astype(np.float32) * scale)."
    assert np.allclose(r, [-1.27, 0.0, 1.27], atol=1e-6), "dequantise = integer * scale."
