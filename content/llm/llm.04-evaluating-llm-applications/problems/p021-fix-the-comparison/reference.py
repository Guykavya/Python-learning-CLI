import math


def tail(n, k):
    """P(X <= k) for X ~ Binomial(n, 1/2)."""
    return sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n


def compare_runs(base, new):
    ids = sorted(set(base) & set(new))
    diff = sum(new[i] - base[i] for i in ids) / len(ids) if ids else 0.0
    improved = sum(1 for i in ids if new[i] > base[i])
    worsened = sum(1 for i in ids if new[i] < base[i])
    ties = len(ids) - improved - worsened
    changed = improved + worsened
    p = min(1.0, 2 * tail(changed, min(improved, worsened))) if changed else 1.0
    verdict = "better" if p < 0.05 and improved > worsened else "worse" if p < 0.05 and worsened > improved else "unclear"
    return {"n": len(ids), "unmatched": sorted(set(base) ^ set(new)), "improved": improved, "worsened": worsened, "ties": ties,
            "diff": diff, "p_value": p, "verdict": verdict}
