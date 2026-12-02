## Hint 1

For one grid value `v`: copy `X`, overwrite the feature column with `v` for **all** rows, and predict. That gives one column of the ICE matrix (one value per row). The partial dependence is a reduction of the ICE matrix.

## Hint 2

```text
for k, v in enumerate(grid):  Xv = X.copy();  Xv[feature] = v;  out[:, k] = predict_proba(Xv)[:, 1]
partial dependence = out.mean(axis=0)
```
