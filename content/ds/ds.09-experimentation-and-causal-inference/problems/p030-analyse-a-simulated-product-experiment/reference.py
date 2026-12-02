import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats


def _two_prop(x_c, n_c, x_t, n_t, alpha=0.05):
    p_c, p_t = x_c / n_c, x_t / n_t
    pooled = (x_c + x_t) / (n_c + n_t)
    z = (p_t - p_c) / math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    se = math.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    zc = stats.norm.ppf(1 - alpha / 2)
    return {"lift": p_t - p_c, "p_value": float(2 * stats.norm.sf(abs(z))), "ci_low": p_t - p_c - zc * se, "ci_high": p_t - p_c + zc * se}


def _welch(y_c, y_t, alpha):
    v_c, v_t = y_c.var(ddof=1) / len(y_c), y_t.var(ddof=1) / len(y_t)
    diff, se = y_t.mean() - y_c.mean(), math.sqrt(v_c + v_t)
    df = (v_c + v_t) ** 2 / (v_c ** 2 / (len(y_c) - 1) + v_t ** 2 / (len(y_t) - 1))
    half = stats.t.ppf(1 - alpha / 2, df) * se
    return {"diff": float(diff), "ci_high": float(diff + half)}


def _smd(x, t):
    x = np.asarray(x, dtype=float)
    return float((x[t].mean() - x[~t].mean()) / math.sqrt((x[t].var(ddof=1) + x[~t].var(ddof=1)) / 2))


def _holm_adjusted(p):
    p = np.asarray(p, dtype=float)
    m = len(p)
    order = np.argsort(p)
    adj = np.minimum(np.maximum.accumulate((m - np.arange(m)) * p[order]), 1.0)
    out = np.empty(m)
    out[order] = adj
    return out


def analyse(df, plan):
    d = df.drop_duplicates("user", keep="first")
    n_c, n_t = int((d["arm"] == 0).sum()), int((d["arm"] == 1).sum())
    total = n_c + n_t
    share = plan["planned_share"]
    srm_p = float(stats.chisquare([n_c, n_t], [total * (1 - share), total * share])[1])
    t = d["arm"].to_numpy() == 1
    balance = {"log_pre_spend": _smd(np.log(d["pre_spend"]), t)}
    for plat in ("ios", "web", "android"):
        balance[plat] = _smd((d["platform"] == plat).astype(float), t)
    trust = {"duplicates_removed": int(len(df) - len(d)), "srm_p": srm_p, "srm_ok": srm_p >= 0.001,
             "balance": balance, "balanced": all(abs(v) < 0.1 for v in balance.values())}
    if not trust["srm_ok"]:
        return {"trust": trust, "primary": None, "adjusted": None, "guardrail": None, "segments": None,
                "decision": "INVALID: sample ratio mismatch; fix the experiment before reading any metric"}
    c, tr = d[d["arm"] == 0], d[d["arm"] == 1]
    primary = _two_prop(int(c["converted"].sum()), len(c), int(tr["converted"].sum()), len(tr))
    X = sm.add_constant(pd.concat([d[["arm"]].astype(float), np.log(d[["pre_spend"]]).rename(columns={"pre_spend": "log_pre"}),
                                   pd.get_dummies(d["platform"], drop_first=True, dtype=float)], axis=1))
    fit = sm.OLS(d["converted"].astype(float), X).fit(cov_type="HC1")
    lo, hi = fit.conf_int().loc["arm"]
    adjusted = {"effect": float(fit.params["arm"]), "ci_low": float(lo), "ci_high": float(hi)}
    lat = _welch(c["latency_ms"].to_numpy(dtype=float), tr["latency_ms"].to_numpy(dtype=float), 0.10)
    margin = float(plan["margin_ms"])
    guardrail = {"increase": lat["diff"], "upper": lat["ci_high"], "margin": margin, "ok": bool(lat["ci_high"] < margin)}
    segments = []
    for plat in sorted(d["platform"].unique()):
        s = d[d["platform"] == plat]
        r = _two_prop(int(s.loc[s["arm"] == 0, "converted"].sum()), int((s["arm"] == 0).sum()), int(s.loc[s["arm"] == 1, "converted"].sum()), int((s["arm"] == 1).sum()))
        segments.append({"segment": plat, "users": int(len(s)), "lift": r["lift"], "p_value": r["p_value"]})
    for seg, ph in zip(segments, _holm_adjusted([s["p_value"] for s in segments])):
        seg["p_holm"] = float(ph)
        seg["significant"] = bool(ph < 0.05 and seg["lift"] > 0)
    if not guardrail["ok"]:
        decision = "DO NOT SHIP: the guardrail may be violated"
    elif adjusted["ci_low"] > 0:
        decision = "SHIP: the primary metric improved with confidence"
    elif adjusted["ci_high"] <= 0:
        decision = "DO NOT SHIP: no benefit or a harm"
    else:
        decision = "INCONCLUSIVE: the interval includes zero; extend the test or accept the uncertainty"
    return {"trust": trust, "primary": primary, "adjusted": adjusted, "guardrail": guardrail, "segments": segments, "decision": decision}
