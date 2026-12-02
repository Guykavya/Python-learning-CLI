from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge


def tune_ridge(X, y, cv):
    pipe = Pipeline([("scale", StandardScaler()), ("ridge", Ridge())])
    return GridSearchCV(pipe, {"ridge__alpha": [1.0]}, cv=cv).fit(X, y)
