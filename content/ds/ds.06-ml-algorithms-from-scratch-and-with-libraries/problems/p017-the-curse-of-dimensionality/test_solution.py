import numpy as np
import pytest

from solution import contrast_table, distance_contrast


def test_exact_value():
    P = np.random.default_rng(5).random((50, 3))
    dist = np.sqrt(((P[1:] - P[0]) ** 2).sum(1))
    expected = (dist.max() - dist.min()) / dist.min()
    assert abs(distance_contrast(3, 50, 5) - expected) < 1e-12, "use default_rng(seed).random((n, d)), distances from P[0] to P[1:] (not to itself, which is 0), and (max - min) / min."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_contrast_falls_with_dimension(seed):
    table = contrast_table([2, 10, 100, 1000], 300, seed)
    assert [d for d, _ in table] == [2, 10, 100, 1000], "one (d, contrast) pair per dimension, in order."
    values = [c for _, c in table]
    assert all(a > b for a, b in zip(values, values[1:])), f"the contrast must fall as d grows: {np.round(values, 3)}"
    assert values[0] > 5 and values[-1] < 0.2, "in 2-D the nearest point is many times closer than the farthest; in 1,000-D nearly all distances are alike."
