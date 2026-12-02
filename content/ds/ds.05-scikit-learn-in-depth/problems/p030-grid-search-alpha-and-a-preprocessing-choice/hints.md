## Hint 1

What name does the pipeline give the first step? What goes into the grid to replace the whole step?

## Hint 2

```text
grid = {"scale": [StandardScaler(), RobustScaler(), "passthrough"], "ridge__alpha": [0.1, 1.0, 10.0]}
GridSearchCV(pipe, grid, scoring="neg_mean_absolute_error", cv=cv).fit(X, y)
```
