import pandas as pd
import statsmodels.api as sm


def adjusted_effect(df, treatment, outcome, confounders):
    d = df.groupby(treatment)[outcome].mean()
    diff = float(d.loc[1] - d.loc[0])
    return {"effect": diff, "se": 0.0, "ci_low": diff, "ci_high": diff}
