import math

import torch

from solution import sinusoidal


def test_shape_dtype_and_position_zero():
    pe = sinusoidal(64, 32)
    assert tuple(pe.shape) == (64, 32) and pe.dtype == torch.float32, "the result must be a (T, C) float32 tensor."
    assert pe[0].tolist() == [0.0, 1.0] * 16, "at t = 0 every sine is 0 and every cosine 1: sine on EVEN columns, cosine on ODD columns."
    assert float(pe.abs().max()) <= 1.0, "sines and cosines stay in [-1, 1]."


def test_values_at_known_positions():
    pe = sinusoidal(50, 32)
    for t in (1, 7, 49):
        assert abs(pe[t, 0].item() - math.sin(t)) < 1e-5 and abs(pe[t, 1].item() - math.cos(t)) < 1e-5, (
            f"column pair 0 is (sin t, cos t); check position {t}.")
    for col in (2, 3, 10, 31):
        i2 = col - col % 2                                         # the even index 2i of this column's pair
        angle = 7 / (10000 ** (i2 / 32))
        want = math.sin(angle) if col % 2 == 0 else math.cos(angle)
        assert abs(pe[7, col].item() - want) < 1e-5, (
            f"PE[7, {col}] should be {want:.6f}: the frequency of a pair uses the EVEN index 2i, 10000^(2i/C).")


def test_dot_product_depends_only_on_the_offset():
    pe = sinusoidal(64, 32).double()
    for k in (1, 5, 13):
        dots = [float(pe[t] @ pe[t + k]) for t in (0, 10, 30, 40)]
        want = sum(math.cos(k / 10000 ** (i / 32)) for i in range(0, 32, 2))
        assert max(dots) - min(dots) < 1e-4 and abs(dots[0] - want) < 1e-4, (
            f"PE[t] . PE[t+{k}] = {[round(d, 4) for d in dots]}: it must equal {want:.4f} for every t.")


def test_positions_break_the_permutation_symmetry():
    pe = sinusoidal(6, 8)
    assert len({tuple(row.tolist()) for row in pe}) == 6, "every position must get a different vector."
