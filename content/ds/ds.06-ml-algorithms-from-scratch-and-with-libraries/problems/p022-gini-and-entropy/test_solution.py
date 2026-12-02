import math
import warnings

import numpy as np
import pytest

from solution import entropy, gini


def test_gini_values():
    assert abs(gini([50, 50]) - 0.5) < 1e-12, "1 - (0.5^2 + 0.5^2) = 0.5: square the shares."
    assert abs(gini([90, 10]) - 0.18) < 1e-12, "gini([90, 10]) = 1 - (0.9^2 + 0.1^2) = 0.18: use shares, not raw counts."
    assert gini([100, 0]) == 0.0, "a pure node has Gini 0."
    assert abs(gini(np.array([1, 1, 1, 1])) - 0.75) < 1e-12, "four equal classes: 1 - 4 * (1/4)^2 = 0.75."


def test_entropy_values():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert entropy([100, 0]) == 0.0, "a zero count contributes 0 (drop it before taking the log), without a warning or nan."
    assert abs(entropy([50, 50]) - 1.0) < 1e-12, "entropy is in BITS: use log2, so a 50/50 node has exactly 1 bit."
    assert abs(entropy([1, 1, 1, 1]) - 2.0) < 1e-12, "four equal classes have an entropy of log2(4) = 2 bits."
    assert abs(entropy([90, 10]) - (-(0.9 * math.log2(0.9) + 0.1 * math.log2(0.1)))) < 1e-12, "entropy = -sum(p * log2(p)) over the non-zero shares: check the 90/10 case."


@pytest.mark.parametrize("bad", [[], [0, 0], [3, -1]])
def test_bad_counts_raise(bad):
    with pytest.raises(ValueError):
        gini(bad)
    with pytest.raises(ValueError):
        entropy(bad)
