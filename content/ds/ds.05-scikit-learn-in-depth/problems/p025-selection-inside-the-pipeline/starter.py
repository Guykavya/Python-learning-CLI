from sklearn.feature_selection import f_regression
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline


def selected_pipeline(k, score_func=f_regression):
    return make_pipeline(Ridge())
