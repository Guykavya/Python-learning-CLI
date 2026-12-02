import math

import numpy as np


def bootstrap_ci(values, n_boot=2000, seed=0, level=0.95):
    v = np.asarray(values, dtype=float)
    return (float(v.mean()), float(v.mean()))


def sign_test_p(improved, worsened):
    return 1.0


def paired_difference(new, base, n_boot=4000, seed=0):
    return {"n": 0, "unmatched": [], "mean_diff": 0.0, "ci_low": 0.0, "ci_high": 0.0, "improved": 0, "worsened": 0, "ties": 0, "verdict": "unclear"}
