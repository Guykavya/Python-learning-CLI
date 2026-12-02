import numpy as np
import pytest
from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.pipeline import make_pipeline


def make_search(seed):
    pipe = make_pipeline(SelectKBest(f_regression), Ridge())
    grid = {"selectkbest__k": [1, 3, 8, 21], "ridge__alpha": [1, 100]}
    return GridSearchCV(pipe, grid, cv=KFold(4, shuffle=True, random_state=seed), scoring="r2")


@pytest.fixture(params=[0, 1, 2])
def noise(request):
    """Pure noise: 60 rows, 30 columns, a target unrelated to every column. The honest R2 cannot be positive."""
    seed = request.param
    r = np.random.default_rng(seed)
    return seed, r.normal(size=(60, 30)), r.normal(size=60)


_CACHE = {}


def cached(key, fn):
    """Compute once per pytest session: a nested search is the slow part."""
    if key not in _CACHE:
        _CACHE[key] = fn()
    return _CACHE[key]
