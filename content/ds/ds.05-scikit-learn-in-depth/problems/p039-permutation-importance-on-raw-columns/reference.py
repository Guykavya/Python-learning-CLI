import pandas as pd
from sklearn.inspection import permutation_importance


def raw_importance(pipe, X_test, y_test, seed):
    r = permutation_importance(pipe, X_test, y_test, n_repeats=5, random_state=seed, scoring="neg_mean_absolute_error")
    return pd.Series(r.importances_mean, index=X_test.columns).sort_values(ascending=False)
