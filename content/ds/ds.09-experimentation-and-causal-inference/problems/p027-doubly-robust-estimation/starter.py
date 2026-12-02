import numpy as np
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression


def aipw_effect(df, treatment, outcome, outcome_cols, propensity_cols, clip=0.01):
    d = df.groupby(treatment)[outcome].mean()
    return float(d.loc[1] - d.loc[0])
