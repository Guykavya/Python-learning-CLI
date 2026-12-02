import numpy as np
import pytest
from sklearn.tree import DecisionTreeClassifier

from solution import best_split


def brute(x, y):
    def g(v):
        _, c = np.unique(v, return_counts=True)
        p = c / c.sum()
        return 1 - np.sum(p ** 2)
    v = np.unique(x)
    best = (None, 0.0)
    for t in v[:-1] / 2 + v[1:] / 2:
        L, R = y[x <= t], y[x > t]
        gain = g(y) - (len(L) * g(L) + len(R) * g(R)) / len(y)
        if best[0] is None or gain > best[1] + 1e-12:
            best = (t, gain)
    return best


def test_examples():
    t, gain = best_split(np.array([1.0, 2.0, 3.0, 4.0]), np.array([0, 0, 1, 1]))
    assert t == 2.5 and abs(gain - 0.5) < 1e-12, "the threshold is the midpoint 2.5 and the gain 0.5 - 0 = 0.5."
    assert best_split(np.array([5.0, 5.0, 5.0]), np.array([0, 1, 0])) == (None, 0.0), "one distinct value: no split possible."


def test_duplicates_are_not_cut():
    x = np.array([1.0, 1.0, 1.0, 2.0, 2.0, 3.0])
    y = np.array([0, 0, 1, 1, 1, 1])
    t, gain = best_split(x, y)
    assert t in (1.5, 2.5), "a threshold can only lie BETWEEN distinct values, never inside a run of equal values."
    assert t == 1.5, "x <= 1.5 gives left [0, 0, 1], right [1, 1, 1]: the best cut here."


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_against_brute_force(seed):
    r = np.random.default_rng(seed)
    x = r.integers(0, 30, 200) / 4.0
    y = (r.random(200) < 1 / (1 + np.exp(-(x - 4)))).astype(int) + (x > 6)
    t, gain = best_split(x, y)
    bt, bgain = brute(x, y)
    assert abs(gain - bgain) < 1e-12, "the gain differs from a brute-force search over every midpoint (3 classes here)."
    assert t == bt, "same gain but another threshold: on a tie keep the SMALLEST threshold."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_same_threshold_as_a_stump(seed):
    r = np.random.default_rng(seed)
    x = r.integers(0, 400, 300) / 8.0                 # exactly representable in float32
    y = (r.random(300) < 1 / (1 + np.exp(-(x - 25) / 4))).astype(int)
    t, gain = best_split(x, y)
    stump = DecisionTreeClassifier(max_depth=1, random_state=0).fit(x[:, None], y)
    assert t == stump.tree_.threshold[0], "a depth-1 DecisionTreeClassifier on this one column picks the same midpoint."


def test_large_input_is_fast():
    import time
    r = np.random.default_rng(9)
    x, y = r.normal(size=2000), r.integers(0, 2, 2000)
    t0 = time.perf_counter()
    best_split(x, y)
    assert time.perf_counter() - t0 < 2.0, "2,000 rows took too long: sort once and use cumulative class counts."
