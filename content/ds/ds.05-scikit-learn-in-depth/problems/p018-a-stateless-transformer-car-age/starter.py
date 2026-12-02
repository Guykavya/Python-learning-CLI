from sklearn.base import BaseEstimator, TransformerMixin


class CarAge(TransformerMixin, BaseEstimator):
    def __init__(self, reference_year=2024):
        self.reference_year = reference_year

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return X
