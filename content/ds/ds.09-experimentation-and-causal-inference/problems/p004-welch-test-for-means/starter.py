import numpy as np
from scipy import stats


def welch(y_c, y_t, alpha=0.05):
    y_c, y_t = np.asarray(y_c, float), np.asarray(y_t, float)
    diff = y_t.mean() - y_c.mean()
    return {"diff": diff, "se": 0.0, "t": 0.0, "df": 0.0, "p_value": 1.0, "ci_low": diff, "ci_high": diff}
