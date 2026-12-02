import math

from scipy import stats


def n_per_arm_prop(p1, delta, alpha=0.05, power=0.8):
    p2 = p1 + delta
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / delta ** 2


def mde_prop(p1, n, alpha=0.05, power=0.8):
    if n <= 0:
        raise ValueError("n must be positive")
    lo, hi = 1e-9, min(1 - p1, 0.5) - 1e-9
    for _ in range(100):
        mid = (lo + hi) / 2
        if n_per_arm_prop(p1, mid, alpha, power) > n:
            lo = mid                                   # still too many users needed: the effect must be bigger
        else:
            hi = mid
    return (lo + hi) / 2
