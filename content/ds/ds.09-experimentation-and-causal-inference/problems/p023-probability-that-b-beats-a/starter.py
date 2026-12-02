import numpy as np


def bayes_ab(x_c, n_c, x_t, n_t, a=1.0, b=1.0, draws=100_000, seed=0):
    return {"p_better": 0.5, "mean_lift": 0.0, "ci": (0.0, 0.0), "loss_ship": 0.0, "loss_hold": 0.0}
