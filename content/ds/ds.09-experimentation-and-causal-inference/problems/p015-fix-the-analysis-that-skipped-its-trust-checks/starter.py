import math

import numpy as np
from scipy import stats


def analyse(df, planned_share=0.5):
    c, t = df[df["arm"] == 0]["converted"], df[df["arm"] == 1]["converted"]
    p_c, p_t = c.mean(), t.mean()
    se = math.sqrt(p_c * (1 - p_c) / len(c) + p_t * (1 - p_t) / len(t))
    return {"status": "ok", "n_control": len(c), "n_treatment": len(t), "lift": p_t - p_c, "ci_low": p_t - p_c - 1.96 * se, "ci_high": p_t - p_c + 1.96 * se}
