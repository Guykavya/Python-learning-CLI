import math


def tail(n, k):
    """P(X <= k) for X ~ Binomial(n, 1/2)."""
    return sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n


def compare_runs(base, new):
    diff = sum(new.values()) / len(new) - sum(base.values()) / len(base)
    ids = sorted(set(base) & set(new))
    improved = sum(1 for i in ids if new[i] >= base[i])
    worsened = sum(1 for i in ids if new[i] < base[i])
    ties = 0
    changed = improved + worsened
    p = tail(changed, min(improved, worsened)) if changed else 1.0
    verdict = "better" if p < 0.05 and improved > worsened else "worse" if p < 0.05 and worsened > improved else "unclear"
    return {"n": len(ids), "unmatched": [], "improved": improved, "worsened": worsened, "ties": ties, "diff": diff, "p_value": p, "verdict": verdict}
