import numpy as np
import pandas as pd


def shap_importance(PHI, names):
    return pd.Series(np.asarray(PHI).mean(axis=0), index=names, name="mean |phi|")
