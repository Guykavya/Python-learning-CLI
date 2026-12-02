import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.utils.validation import check_is_fitted


class RareGrouper(TransformerMixin, BaseEstimator):
    def __init__(self, min_count=50, other="other"):
        self.min_count = min_count
        self.other = other

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        self.feature_names_in_ = np.asarray(X.columns, dtype=object)
        self.frequent_ = {c: set(X[c].value_counts()[lambda s: s >= self.min_count].index) for c in X.columns}
        return self

    def transform(self, X):
        check_is_fitted(self, "frequent_")
        out = pd.DataFrame(X).copy()
        for c, keep in self.frequent_.items():
            out[c] = out[c].where(out[c].isin(keep), self.other)
        return out

    def get_feature_names_out(self, input_features=None):
        return self.feature_names_in_
