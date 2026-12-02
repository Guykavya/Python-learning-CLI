import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler
from sklearn.utils.validation import check_is_fitted


class CarAge(BaseEstimator, TransformerMixin):
    """From columns [year, listed_on, mileage_km] make age at listing and kilometres per year."""

    def fit(self, X, y=None):
        self.feature_names_in_ = np.asarray(X.columns, dtype=object)
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        check_is_fitted(self, "n_features_in_")
        listed_year = pd.to_datetime(X["listed_on"]).dt.year
        age = (listed_year - X["year"]).clip(lower=0)
        return pd.DataFrame({"age_at_listing": age, "km_per_year": X["mileage_km"] / age.clip(lower=1)}, index=X.index)

    def get_feature_names_out(self, input_features=None):
        return np.array(["age_at_listing", "km_per_year"], dtype=object)


def make_prep(*, age=False, text=False, poly=False, target_encode=False):
    return ColumnTransformer([("num", StandardScaler(), ["year"])], sparse_threshold=0)
