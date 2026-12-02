import math

import numpy as np


def cuped(y, x, treated, max_z=3.5):
    y, x, treated = np.asarray(y, dtype=float), np.asarray(x, dtype=float), np.asarray(treated, dtype=bool)
    smd = (x[treated].mean() - x[~treated].mean()) / math.sqrt((x[treated].var(ddof=1) + x[~treated].var(ddof=1)) / 2)
    z = smd / math.sqrt(1 / treated.sum() + 1 / (~treated).sum())
    if abs(z) > max_z:
        raise ValueError(f"the covariate differs between the arms (z = {z:.1f}): it may not be a pre-treatment measurement")
    theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1)
    return y - theta * (x - x.mean())
