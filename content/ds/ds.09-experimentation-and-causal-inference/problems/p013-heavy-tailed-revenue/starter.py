import math

import numpy as np
from scipy import stats


def winsorised_welch(y_c, y_t, q=0.995, alpha=0.05):
    return {"diff": 0.0, "se": 1.0, "p_value": 1.0, "ci_low": 0.0, "ci_high": 0.0, "cap": float("inf")}
