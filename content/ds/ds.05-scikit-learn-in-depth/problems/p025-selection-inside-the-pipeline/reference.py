from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def selected_pipeline(k, score_func=f_regression):
    return make_pipeline(StandardScaler(), SelectKBest(score_func, k=k), Ridge())
