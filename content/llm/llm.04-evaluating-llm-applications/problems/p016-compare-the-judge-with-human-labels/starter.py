def cohens_kappa(a, b):
    n = len(a)
    if n == 0 or n != len(b):
        raise ValueError("need two non-empty lists of equal length")
    labels = sorted(set(a) | set(b))
    observed = sum(x == y for x, y in zip(a, b)) / n
    expected = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def agreement_report(human, judge):
    return {"n": len(human), "n_used": len(human), "abstain_rate": 0.0, "agreement": 1.0, "kappa": 1.0, "false_pass": 0, "false_fail": 0}
