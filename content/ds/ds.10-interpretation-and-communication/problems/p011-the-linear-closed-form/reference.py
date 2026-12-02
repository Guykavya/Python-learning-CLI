import numpy as np


def linear_shap(w, x, background_mean):
    return np.asarray(w, dtype=float) * (np.asarray(x, dtype=float) - np.asarray(background_mean, dtype=float))
