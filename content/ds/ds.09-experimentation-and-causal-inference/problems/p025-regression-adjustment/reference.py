import statsmodels.api as sm


def adjusted_effect(df, treatment, outcome, confounders):
    X = sm.add_constant(df[[treatment] + list(confounders)].astype(float))
    fit = sm.OLS(df[outcome].astype(float), X).fit(cov_type="HC1")
    lo, hi = fit.conf_int().loc[treatment]
    return {"effect": float(fit.params[treatment]), "se": float(fit.bse[treatment]), "ci_low": float(lo), "ci_high": float(hi)}
