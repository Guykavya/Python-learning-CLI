from scipy import stats


def posterior(x, n, a=1.0, b=1.0):
    return {"a": a, "b": b, "mean": a / (a + b), "ci_low": 0.0, "ci_high": 1.0}
