from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = ["year", "mileage_km", "engine_cc", "owners"]
CAT = ["brand", "model", "fuel", "transmission", "city"]


def full_pipeline():
    num = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    cat = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    prep = ColumnTransformer([("num", num, NUM), ("cat", cat, CAT)])
    return make_pipeline(prep, Ridge(alpha=1.0))
