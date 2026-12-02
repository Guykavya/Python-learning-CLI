import numpy as np
import pytest
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer


@pytest.fixture
def make_pipe():
    def make():
        # a stateless first step: a zero-weight row then leaves no trace in the pipeline
        return Pipeline([("log", FunctionTransformer(np.log1p)), ("ridge", Ridge(alpha=1.0))])
    return make


@pytest.fixture
def data():
    r = np.random.default_rng(0)
    X = r.uniform(0, 10, size=(80, 3))
    y = X @ np.array([1.0, 2.0, -1.0]) + r.normal(0, 1, 80)
    return X, y
