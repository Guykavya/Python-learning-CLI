from sklearn.dummy import DummyRegressor
from sklearn.pipeline import make_pipeline


def full_pipeline():
    return make_pipeline(DummyRegressor())
