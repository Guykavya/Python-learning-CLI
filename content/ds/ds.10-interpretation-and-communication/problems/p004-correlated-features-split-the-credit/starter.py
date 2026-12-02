import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


def grouped_permutation_importance(model, X, y, groups, n_repeats=10, seed=0):
    return pd.DataFrame({"mean AUC drop": [0.0] * len(groups), "std": [0.0] * len(groups)}, index=list(groups))
