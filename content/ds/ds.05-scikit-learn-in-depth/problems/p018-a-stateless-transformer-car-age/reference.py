import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class CarAge(TransformerMixin, BaseEstimator):
    def __init__(self, reference_year=2024):
        self.reference_year = reference_year

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        age = (self.reference_year - X["year"]).clip(lower=0)
        return pd.DataFrame({"age": age, "km_per_year": X["mileage_km"] / age.clip(lower=1)}, index=X.index)

    def get_feature_names_out(self, input_features=None):
        return np.array(["age", "km_per_year"], dtype=object)
