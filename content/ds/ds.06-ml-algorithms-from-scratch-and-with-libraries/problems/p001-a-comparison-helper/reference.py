import numpy as np


def compare(name, ours, theirs, tol=1e-6):
    a = np.asarray(ours, dtype=float)
    b = np.asarray(theirs, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"{name}: shapes differ, {a.shape} against {b.shape}")
    if np.isnan(a).any() or np.isnan(b).any():
        diff = float("inf")
    else:
        diff = float(np.max(np.abs(a - b))) if a.size else 0.0
    ok = diff <= tol
    verdict = "MATCH" if ok else "DIFFERENT"
    return ok, diff, f"{name}: max |ours - sklearn| = {diff:.2e} -> {verdict}"
