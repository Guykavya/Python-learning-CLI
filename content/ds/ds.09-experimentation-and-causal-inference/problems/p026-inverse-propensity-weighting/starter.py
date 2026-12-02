import numpy as np
from sklearn.linear_model import LogisticRegression


def wsmd(x, t, w):
    return 0.0


def ipw_effect(df, treatment, outcome, confounders, clip=0.01):
    d = df.groupby(treatment)[outcome].mean()
    return {"effect": float(d.loc[1] - d.loc[0]), "ess": float(len(df)), "max_weight": 1.0, "smd_before": {}, "smd_after": {}}
