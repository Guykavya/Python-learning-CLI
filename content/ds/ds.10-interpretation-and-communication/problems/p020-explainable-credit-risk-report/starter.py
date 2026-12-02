import itertools
import math

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score


def credit_report(model, X_train, X_test, y_test, applicant_ids, cfg):
    return {"auc": {}, "importance": pd.Series(dtype=float), "groups": {}, "applicants": {}, "efficiency_error": 0.0}
