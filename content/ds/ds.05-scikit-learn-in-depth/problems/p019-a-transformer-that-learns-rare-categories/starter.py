from sklearn.base import BaseEstimator, TransformerMixin


class RareGrouper(TransformerMixin, BaseEstimator):
    def __init__(self, min_count=50, other="other"):
        self.min_count = min_count
        self.other = other

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return X
