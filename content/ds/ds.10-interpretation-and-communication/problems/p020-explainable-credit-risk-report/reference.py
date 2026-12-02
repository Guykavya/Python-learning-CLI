import itertools
import math

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score


def shapley_exact(f, x, background):
    x, B = np.asarray(x, dtype=float), np.asarray(background, dtype=float)
    d = len(x)
    M = 1 << d
    subsets = np.arange(M)
    mask = ((subsets[:, None] >> np.arange(d)) & 1).astype(bool)
    Z = np.where(mask[:, None, :], x[None, None, :], B[None, :, :])
    v = np.asarray(f(Z.reshape(-1, d))).reshape(M, len(B)).mean(axis=1)
    size = mask.sum(axis=1)
    w = np.array([math.factorial(s) * math.factorial(d - s - 1) / math.factorial(d) for s in range(d)])
    phi = np.zeros(d)
    for i in range(d):
        without = subsets[~mask[:, i]]
        phi[i] = np.sum(w[size[without]] * (v[without | (1 << i)] - v[without]))
    return phi, float(v[0]), float(v[M - 1])


def reason_codes(phi, names, texts, forbidden=(), k=3):
    out = []
    for i in np.argsort(-np.asarray(phi), kind="stable"):
        if phi[i] <= 0:
            break
        if names[i] in forbidden or names[i] not in texts:
            continue
        out.append((names[i], texts[names[i]], float(phi[i])))
        if len(out) == k:
            break
    return out


def counterfactual(predict_proba, x, names, actionable, cutoff, scale, steps=11, max_features=3):
    x = np.asarray(x, dtype=float)
    p0 = float(predict_proba(x[None, :])[0])
    if p0 < cutoff:
        return p0, None
    cands = [n for n in actionable if n in names]
    grids = {n: np.linspace(x[names.index(n)], min(x[names.index(n)], actionable[n]), steps)[1:] for n in cands}
    for k in range(1, max_features + 1):
        best = None
        for combo in itertools.combinations(cands, k):
            for vals in itertools.product(*[grids[c] for c in combo]):
                z = x.copy()
                for c, v in zip(combo, vals):
                    z[names.index(c)] = v
                p = float(predict_proba(z[None, :])[0])
                if p < cutoff:
                    cost = sum(abs(z[names.index(c)] - x[names.index(c)]) / scale[names.index(c)] for c in combo)
                    if best is None or cost < best[0]:
                        best = (cost, {c: (x[names.index(c)], z[names.index(c)]) for c in combo}, p)
        if best is not None:
            return p0, best
    return p0, None


def auc_pairs(y_true, score):
    y_true, score = np.asarray(y_true), np.asarray(score)
    pos, neg = score[y_true == 1], score[y_true == 0]
    ranks = stats.rankdata(np.r_[pos, neg])
    return float((ranks[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def credit_report(model, X_train, X_test, y_test, applicant_ids, cfg):
    names = list(X_test.columns)
    y_test = np.asarray(y_test)
    cutoff = cfg["cutoff"]
    seed = cfg.get("seed", 0)
    p = model.predict_proba(X_test)[:, 1]
    log_odds = lambda A: model.decision_function(pd.DataFrame(A, columns=names))
    proba = lambda A: model.predict_proba(pd.DataFrame(A, columns=names))[:, 1]
    bg = X_train.sample(cfg.get("n_background", 50), random_state=seed).to_numpy(dtype=float)
    scale = X_train.std().to_numpy()

    rows = np.random.default_rng(seed).choice(len(X_test), 30, replace=False)
    err = 0.0
    phis = []
    for i in rows:
        phi, base, fx = shapley_exact(log_odds, X_test.iloc[i].to_numpy(dtype=float), bg)
        phis.append(phi)
        err = max(err, abs(phi.sum() + base - fx))
    imp = pd.Series(np.abs(np.array(phis)).mean(axis=0), index=names, name="mean |phi|").sort_values(ascending=False)

    groups = {}
    g = X_test[cfg["group_column"]].to_numpy()
    for val in sorted(np.unique(g)):
        m = g == val
        approved = p[m] < cutoff
        yy = y_test[m]
        groups[val] = {"n": int(m.sum()), "approval_rate": float(approved.mean()),
                       "good_declined": float((~approved)[yy == 0].mean()), "defaulters_approved": float(approved[yy == 1].mean()),
                       "mean_predicted": float(p[m].mean()), "default_rate": float(yy.mean())}

    applicants = {}
    for aid in applicant_ids:
        i = X_test.index.get_loc(aid)
        x = X_test.iloc[i].to_numpy(dtype=float)
        prob = float(p[i])
        if prob < cutoff:
            applicants[aid] = {"probability": prob, "decision": "approve", "reasons": [], "counterfactual": None}
            continue
        phi, base, fx = shapley_exact(log_odds, x, bg)
        err = max(err, abs(phi.sum() + base - fx))
        reasons = reason_codes(phi, names, cfg["texts"], cfg.get("forbidden", ()), cfg.get("k", 3))
        _, best = counterfactual(proba, x, names, cfg["actionable"], cutoff, scale, cfg.get("steps", 9), cfg.get("max_features", 2))
        cf = None if best is None else {"changes": best[1], "new_probability": best[2]}
        applicants[aid] = {"probability": prob, "decision": "decline", "reasons": reasons, "counterfactual": cf}
    return {"auc": {"pairs": auc_pairs(y_test, p), "sklearn": float(roc_auc_score(y_test, p))}, "importance": imp,
            "groups": groups, "applicants": applicants, "efficiency_error": float(err)}
