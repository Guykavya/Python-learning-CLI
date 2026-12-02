import numpy as np


def bayes_ab(x_c, n_c, x_t, n_t, a=1.0, b=1.0, draws=100_000, seed=0):
    r = np.random.default_rng(seed)
    p_c = r.beta(a + x_c, b + n_c - x_c, draws)
    p_t = r.beta(a + x_t, b + n_t - x_t, draws)
    diff = p_t - p_c
    return {"p_better": float((diff > 0).mean()), "mean_lift": float(diff.mean()),
            "ci": (float(np.quantile(diff, 0.025)), float(np.quantile(diff, 0.975))),
            "loss_ship": float(np.maximum(-diff, 0).mean()), "loss_hold": float(np.maximum(diff, 0).mean())}
