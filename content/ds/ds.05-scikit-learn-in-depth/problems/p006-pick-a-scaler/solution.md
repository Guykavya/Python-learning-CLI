## Approach

Keep the three classes in a dictionary, build the chosen one, `fit` on the training array, `transform` both arrays with the same fitted object.

## Code

```python
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

SCALERS = {"standard": StandardScaler, "minmax": MinMaxScaler, "robust": RobustScaler}


def scale(X_train, X_test, kind):
    if kind not in SCALERS:
        raise ValueError(f"unknown scaler {kind!r}")
    s = SCALERS[kind]().fit(X_train)
    return s.transform(X_train), s.transform(X_test)
```

## Cost

One pass over the training rows to learn, one pass per array to transform.

## Another way

Put the scaler inside a pipeline (section 4): the pipeline then does this for you in every cross-validation fold.
