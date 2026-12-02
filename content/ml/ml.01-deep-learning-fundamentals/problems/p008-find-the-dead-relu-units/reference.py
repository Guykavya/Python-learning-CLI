import numpy as np


def dead_units(H):
    H = np.asarray(H)
    return float(np.mean(np.all(H == 0, axis=0)))
