import math

from scipy import stats


def two_prop_test(x_c, n_c, x_t, n_t, alpha=0.05):
    if n_c <= 0 or n_t <= 0 or not (0 <= x_c <= n_c) or not (0 <= x_t <= n_t):
        raise ValueError("counts must satisfy 0 <= x <= n and n > 0")
    p_c, p_t = x_c / n_c, x_t / n_t
    pooled = (x_c + x_t) / (n_c + n_t)
    if pooled in (0.0, 1.0):
        z, p_value = 0.0, 1.0
    else:
        z = (p_t - p_c) / math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
        p_value = float(2 * stats.norm.sf(abs(z)))
    se = math.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    zc = stats.norm.ppf(1 - alpha / 2)
    diff = p_t - p_c
    return {"p_control": p_c, "p_treatment": p_t, "diff": diff, "relative_lift": diff / p_c if p_c else float("nan"),
            "z": z, "p_value": p_value, "ci_low": diff - zc * se, "ci_high": diff + zc * se}
