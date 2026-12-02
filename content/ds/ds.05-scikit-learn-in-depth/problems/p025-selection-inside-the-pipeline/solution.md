## Approach

Put the selector between the scaler and the model. Cross-validation then clones the whole pipeline for every fold and fits all three steps on the training rows only, so the held-out rows never influence which columns are kept.

## Code

```python
from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def selected_pipeline(k, score_func=f_regression):
    return make_pipeline(StandardScaler(), SelectKBest(score_func, k=k), Ridge())
```

## Cost

`f_regression` is one pass per column; the Ridge sees only `k` columns.

## Another way

`SelectFromModel(Lasso())` selects with a model's coefficients; the same rule holds: keep it inside the pipeline.
