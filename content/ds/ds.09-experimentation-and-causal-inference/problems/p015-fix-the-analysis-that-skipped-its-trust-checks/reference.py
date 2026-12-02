import math

import numpy as np
from scipy import stats


def analyse(df, planned_share=0.5):
    d = df.drop_duplicates("user", keep="first")
    removed = int(len(df) - len(d))
    n_c, n_t = int((d["arm"] == 0).sum()), int((d["arm"] == 1).sum())
    total = n_c + n_t
    srm_p = float(stats.chisquare([n_c, n_t], [total * (1 - planned_share), total * planned_share])[1])
    if srm_p < 0.001:
        return {"status": "refused", "reason": f"sample ratio mismatch (p = {srm_p:.2e}): the arms are not comparable, fix the experiment before reading any metric",
                "srm_p": srm_p, "duplicates_removed": removed}
    x_c, x_t = int(d.loc[d["arm"] == 0, "converted"].sum()), int(d.loc[d["arm"] == 1, "converted"].sum())
    p_c, p_t = x_c / n_c, x_t / n_t
    pooled = (x_c + x_t) / total
    z = (p_t - p_c) / math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    se = math.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    return {"status": "ok", "n_control": n_c, "n_treatment": n_t, "lift": p_t - p_c, "ci_low": p_t - p_c - 1.96 * se, "ci_high": p_t - p_c + 1.96 * se,
            "p_value": float(2 * stats.norm.sf(abs(z))), "srm_p": srm_p, "duplicates_removed": removed}
