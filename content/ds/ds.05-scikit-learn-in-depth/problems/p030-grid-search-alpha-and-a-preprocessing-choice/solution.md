## Approach

A grid value for a step name replaces that step in the pipeline; `"passthrough"` replaces it by nothing. Nested parameters use the double-underscore name from problem 3.

## Code

```python
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import RobustScaler, StandardScaler


def tune_ridge(X, y, cv):
    pipe = Pipeline([("scale", StandardScaler()), ("ridge", Ridge())])
    grid = {"scale": [StandardScaler(), RobustScaler(), "passthrough"], "ridge__alpha": [0.1, 1.0, 10.0]}
    return GridSearchCV(pipe, grid, scoring="neg_mean_absolute_error", cv=cv).fit(X, y)
```

## Cost

9 candidates x the number of folds fits, plus one refit.

## Another way

`RandomizedSearchCV` with a distribution for `alpha` (problem 31) when the grid gets large. Remember that the best score of a search is optimistic (problem 33).
