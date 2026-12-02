import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler, TargetEncoder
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


LOW = ["brand", "fuel", "transmission", "city"]
NUM = ["year", "mileage_km", "engine_cc", "owners"]


def make_prep(*, age=False, text=False, poly=False, target_encode=False):
    parts = [
        ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), NUM),
        ("low", make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore")), LOW),
    ]
    if target_encode:
        parts.append(("model_te", TargetEncoder(target_type="continuous", random_state=0), ["model"]))
    else:
        parts.append(("model_ohe", OneHotEncoder(handle_unknown="ignore", min_frequency=0.01), ["model"]))
    if age:
        parts.append(("age", make_pipeline(CarAge(), SimpleImputer(strategy="median"), StandardScaler()), ["year", "listed_on", "mileage_km"]))
    if text:
        parts.append(("text", TfidfVectorizer(ngram_range=(1, 2), min_df=10), "description"))
    if poly:
        parts.append(("poly", make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                            PolynomialFeatures(degree=2, include_bias=False)), ["year", "mileage_km", "owners"]))
    return ColumnTransformer(parts, remainder="drop", sparse_threshold=0)
