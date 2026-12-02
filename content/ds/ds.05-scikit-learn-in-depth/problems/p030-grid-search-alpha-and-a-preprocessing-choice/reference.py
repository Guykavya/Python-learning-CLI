from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import RobustScaler, StandardScaler


def tune_ridge(X, y, cv):
    pipe = Pipeline([("scale", StandardScaler()), ("ridge", Ridge())])
    grid = {"scale": [StandardScaler(), RobustScaler(), "passthrough"], "ridge__alpha": [0.1, 1.0, 10.0]}
    return GridSearchCV(pipe, grid, scoring="neg_mean_absolute_error", cv=cv).fit(X, y)
