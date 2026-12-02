## Approach

One loop over the models, one call to `cross_val_score` each, the same `cv` object every time. A DataFrame built from a dict of equal-length arrays gives one column per model.

## Code

```python
import pandas as pd
from sklearn.model_selection import cross_val_score


def compare_models(models, X, y, cv):
    cols = {name: -cross_val_score(m, X, y, cv=cv, scoring="neg_mean_absolute_error") for name, m in models.items()}
    return pd.DataFrame(cols)
```

## Cost

`len(models) * len(cv)` fits.

## Another way

`cross_validate(..., return_train_score=True)` also returns the training scores and the fit times, which shows over-fitting at a glance.

(A *generator* such as `KFold(...).split(X)` can be used only once; that is why the caller passes a list.)
