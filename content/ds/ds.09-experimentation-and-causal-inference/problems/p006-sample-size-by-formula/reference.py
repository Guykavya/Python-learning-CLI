from scipy import stats


def n_per_arm_prop(p1, delta, alpha=0.05, power=0.8):
    p2 = p1 + delta
    if delta == 0 or not (0 < p1 < 1) or not (0 < p2 < 1):
        raise ValueError("delta must be non-zero and both rates must lie in (0, 1)")
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return float((za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / delta ** 2)


def n_per_arm_mean(sigma, delta, alpha=0.05, power=0.8):
    if delta == 0 or sigma <= 0:
        raise ValueError("delta must be non-zero and sigma positive")
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return float(2 * (za + zb) ** 2 * sigma ** 2 / delta ** 2)
