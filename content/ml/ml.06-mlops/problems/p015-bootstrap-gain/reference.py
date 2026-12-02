import numpy as np
from sklearn.metrics import roc_auc_score


def auc_gain(y, p_champ, p_cand, n_boot=80, seed=0):
    """Paired bootstrap of AUC(candidate) - AUC(champion). Returns (mean, (lo, hi))."""
    rng = np.random.default_rng(seed)
    y = np.asarray(y)
    gains = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        if y[idx].min() == y[idx].max():
            continue
        gains.append(roc_auc_score(y[idx], p_cand[idx]) - roc_auc_score(y[idx], p_champ[idx]))
    lo, hi = np.percentile(gains, [2.5, 97.5])
    return float(np.mean(gains)), (float(lo), float(hi))


def should_promote(y, p_champion, p_candidate, n_boot=400, seed=0, min_gain=0.0):
    """Returns {'gain': mean, 'interval': (lo, hi), 'promote': bool}."""
    gain, (lo, hi) = auc_gain(y, p_champion, p_candidate, n_boot=n_boot, seed=seed)
    return {"gain": gain, "interval": (lo, hi), "promote": bool(lo > min_gain)}
