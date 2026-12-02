import itertools

import numpy as np


def counterfactual(predict_proba, x, names, actionable, cutoff, scale, steps=11, max_features=3):
    x = np.asarray(x, dtype=float)
    p0 = float(predict_proba(x[None, :])[0])
    return p0, None
