import numpy as np

NUM, CAT = ["tenure_months", "monthly_spend", "support_tickets"], ["plan", "region"]


def psi_numeric(ref, cur, edges, eps=1e-4):
    p = np.clip(np.histogram(ref, edges)[0] / len(ref), eps, None)
    q = np.clip(np.histogram(cur, edges)[0] / len(cur), eps, None)
    return float(np.sum((q - p) * np.log(q / p)))


def psi_categorical(ref_shares, cur_values, eps=1e-4):
    cats = sorted(set(ref_shares) | set(cur_values))
    p = np.array([ref_shares.get(c, 0.0) for c in cats]).clip(eps)
    q = np.array([np.mean(np.asarray(cur_values) == c) for c in cats]).clip(eps)
    return float(np.sum((q - p) * np.log(q / p)))


class Reference:
    """What 'normal' looked like at training time: decile edges for numbers, category shares, the score distribution."""
    def __init__(self, df, scores, bins=10):
        self.edges = {}
        for c in NUM:
            e = np.unique(np.quantile(df[c], np.linspace(0, 1, bins + 1)))
            e[0], e[-1] = -np.inf, np.inf
            self.edges[c] = e
        self.values = {c: df[c].to_numpy() for c in NUM}
        self.shares = {c: df[c].value_counts(normalize=True).to_dict() for c in CAT}
        e = np.unique(np.quantile(scores, np.linspace(0, 1, bins + 1)))
        e[0], e[-1] = -np.inf, np.inf
        self.score_edges, self.scores = e, np.asarray(scores)


def drift_report(ref, window, scores, min_rows=300, psi_alert=0.2):
    """status 'insufficient data' / 'ok' / 'DRIFT', the PSI of every feature, the alert list and the score PSI."""
    if len(window) < min_rows:
        return {"status": "insufficient data", "n": len(window), "alerts": []}
    psi = {c: psi_numeric(ref.values[c], window[c].to_numpy(), ref.edges[c]) for c in NUM}
    psi.update({c: psi_categorical(ref.shares[c], window[c].tolist()) for c in CAT})
    alerts = sorted(c for c, v in psi.items() if v > psi_alert)
    return {"status": "DRIFT" if alerts else "ok", "n": len(window), "psi": psi, "alerts": alerts,
            "score_psi": psi_numeric(ref.scores, np.asarray(scores), ref.score_edges)}


def first_alert_day(statuses, consecutive=2):
    """1-based day on which `consecutive` DRIFT days in a row are completed, or None."""
    run = 0
    for day, status in enumerate(statuses, 1):
        run = run + 1 if status == "DRIFT" else 0
        if run >= consecutive:
            return day
    return None
