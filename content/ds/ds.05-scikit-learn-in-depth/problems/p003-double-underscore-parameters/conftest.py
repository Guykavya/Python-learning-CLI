import pytest
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


@pytest.fixture
def pipe():
    return make_pipeline(StandardScaler(), Ridge(alpha=1.0))
