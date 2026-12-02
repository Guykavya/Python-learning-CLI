import numpy as np
import pandas as pd


def shap_importance(PHI, names):
    s = pd.Series(np.abs(np.asarray(PHI, dtype=float)).mean(axis=0), index=list(names), name="mean |phi|")
    return s.sort_values(ascending=False)
