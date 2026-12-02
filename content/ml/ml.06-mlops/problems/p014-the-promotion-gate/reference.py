import time

import numpy as np
from sklearn.metrics import roc_auc_score


def auc_gain(y, p_champ, p_cand, n_boot=80, seed=0):
    rng = np.random.default_rng(seed)
    gains = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        gains.append(roc_auc_score(y[idx], p_cand[idx]) - roc_auc_score(y[idx], p_champ[idx]))
    lo, hi = np.percentile(gains, [2.5, 97.5])
    return float(np.mean(gains)), (float(lo), float(hi))


def ece(y, p, bins=10):
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges) - 1, 0, bins - 1)
    e = 0.0
    for b in range(bins):
        if (idx == b).any():
            e += (idx == b).mean() * abs(p[idx == b].mean() - y[idx == b].mean())
    return float(e)


def p95_latency_ms(model, X, clock=time.perf_counter, reps=15, batch=200):
    ts = []
    for _ in range(reps):
        t0 = clock()
        model.predict_proba(X[:batch])
        ts.append((clock() - t0) * 1000)
    return float(np.percentile(ts, 95))


def gate(champ, cand, X, y, min_gain=0.0, max_ece=0.05, max_latency_ms=50.0, clock=time.perf_counter):
    """Return (ok, reasons): reasons has one entry for every failing rule."""
    p_champ, p_cand = champ.predict_proba(X)[:, 1], cand.predict_proba(X)[:, 1]
    _, (lo, _) = auc_gain(y, p_champ, p_cand)
    error = ece(y, p_cand)
    latency = p95_latency_ms(cand, X, clock=clock)
    reasons = []
    if not lo > min_gain:
        reasons.append(f"gain: interval lower bound {lo:+.4f} is not above min_gain {min_gain}")
    if error > max_ece:
        reasons.append(f"ece: {error:.4f} is above max_ece {max_ece}")
    if latency > max_latency_ms:
        reasons.append(f"latency: p95 {latency:.1f} ms is above max_latency_ms {max_latency_ms}")
    return not reasons, reasons
