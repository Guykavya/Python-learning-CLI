import numpy as np
from sklearn.metrics import roc_auc_score


def auc_gain(y, p_champ, p_cand, n_boot=80, seed=0):
    """Paired bootstrap of AUC(candidate) - AUC(champion). Returns (mean, (lo, hi))."""
    return 0.0, (0.0, 0.0)


def should_promote(y, p_champion, p_candidate, n_boot=400, seed=0, min_gain=0.0):
    """Returns {'gain': mean, 'interval': (lo, hi), 'promote': bool}."""
    return {"gain": 0.0, "interval": (0.0, 0.0), "promote": False}
