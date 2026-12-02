import math
from scipy import stats


def two_prop_test(x_c, n_c, x_t, n_t, alpha=0.05):
    p_c, p_t = x_c / n_c, x_t / n_t
    return {"p_control": p_c, "p_treatment": p_t, "diff": p_t - p_c}
