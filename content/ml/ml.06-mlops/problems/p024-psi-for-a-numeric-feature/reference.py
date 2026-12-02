import numpy as np


def psi_numeric(ref, cur, edges, eps=1e-4):
    """Population stability index of cur against ref, for the given bin edges."""
    p = np.clip(np.histogram(ref, edges)[0] / len(ref), eps, None)
    q = np.clip(np.histogram(cur, edges)[0] / len(cur), eps, None)
    return float(np.sum((q - p) * np.log(q / p)))
