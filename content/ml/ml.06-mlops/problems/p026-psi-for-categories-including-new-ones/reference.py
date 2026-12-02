import numpy as np


def psi_categorical(ref_shares, cur_values, eps=1e-4):
    """PSI between reference category shares and the categories seen in a window."""
    if len(cur_values) == 0:
        raise ValueError("empty window: nothing to compare with the reference")
    cur = np.asarray(cur_values)
    cats = sorted(set(ref_shares) | set(cur.tolist()))
    p = np.array([ref_shares.get(c, 0.0) for c in cats]).clip(eps)
    q = np.array([np.mean(cur == c) for c in cats]).clip(eps)
    return float(np.sum((q - p) * np.log(q / p)))
