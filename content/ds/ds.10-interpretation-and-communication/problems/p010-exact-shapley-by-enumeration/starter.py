import math

import numpy as np


def shapley_exact(f, x, background):
    d = len(x)
    return np.zeros(d), 0.0, 0.0
