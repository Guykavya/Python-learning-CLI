from scipy import stats


def posterior(x, n, a=1.0, b=1.0):
    if n < 0 or not (0 <= x <= n) or a <= 0 or b <= 0:
        raise ValueError("need 0 <= x <= n and positive prior parameters")
    pa, pb = a + x, b + n - x
    return {"a": pa, "b": pb, "mean": pa / (pa + pb),
            "ci_low": float(stats.beta.ppf(0.025, pa, pb)), "ci_high": float(stats.beta.ppf(0.975, pa, pb))}
