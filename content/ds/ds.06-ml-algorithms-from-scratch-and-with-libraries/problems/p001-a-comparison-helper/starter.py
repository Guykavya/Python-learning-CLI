import numpy as np


def compare(name, ours, theirs, tol=1e-6):
    diff = float(np.max(np.abs(np.asarray(ours) - np.asarray(theirs))))
    return diff <= tol, diff, name
