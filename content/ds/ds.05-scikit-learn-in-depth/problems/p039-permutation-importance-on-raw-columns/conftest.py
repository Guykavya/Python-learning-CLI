import numpy as np
import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


@pytest.fixture(scope="module")
def planted():
    """strong: big effect; mid: small effect; noise: no effect; grp: a categorical with a medium effect."""
    r = np.random.default_rng(0)
    n = 900
    X = pd.DataFrame({
        "strong": r.normal(size=n),
        "mid": r.normal(size=n),
        "noise": r.normal(size=n),
        "grp": r.choice(["a", "b", "c"], n),
    })
    y = 5 * X["strong"] + 1.0 * X["mid"] + X["grp"].map({"a": 0.0, "b": 2.0, "c": 4.0}) + r.normal(0, 0.5, n)
    prep = ColumnTransformer([("n", StandardScaler(), ["strong", "mid", "noise"]), ("c", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["grp"])])
    pipe = make_pipeline(prep, Ridge(alpha=1.0)).fit(X.iloc[:600], y.iloc[:600])
    return pipe, X.iloc[600:], y.iloc[600:]
