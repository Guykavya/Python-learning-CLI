import numpy as np


def ece_table(conf, correct, bins=5):
    """(rows, ece): rows = [(lo, hi, n, mean_conf, accuracy)] for non-empty bins; bins [lo, hi), the last one closed at 1.0."""
    conf, correct = np.asarray(conf, dtype=float), np.asarray(correct, dtype=float)
    if conf.shape != correct.shape:
        raise ValueError("conf and correct must have the same length")
    if conf.size and (conf.min() < 0.5 or conf.max() > 1.0):
        raise ValueError("confidences of a two-class model lie between 0.5 and 1")
    edges = np.linspace(0.5, 1.0, bins + 1)
    rows, ece = [], 0.0
    for k in range(bins):
        lo, hi = edges[k], edges[k + 1]
        sel = (conf >= lo) & ((conf < hi) | ((k == bins - 1) & (conf == hi)))
        if sel.any():
            mc, acc = float(conf[sel].mean()), float(correct[sel].mean())
            rows.append((float(lo), float(hi), int(sel.sum()), mc, acc))
            ece += float(sel.mean()) * abs(mc - acc)
    return rows, float(ece)
