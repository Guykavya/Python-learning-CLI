## Approach

The imputer learns one median per column in `fit` (`statistics_`). `add_indicator=True` appends a `MissingIndicator` whose columns are chosen in `fit` too: only columns with gaps in the training data get one.

## Code

```python
from sklearn.impute import SimpleImputer


def impute(X_train, X_test):
    imp = SimpleImputer(strategy="median", add_indicator=True).fit(X_train)
    return imp.transform(X_train), imp.transform(X_test)
```

## Cost

One pass to learn the medians, one per transform.

## Another way

`fillna(X_train.median())` fills the gaps but cannot add the indicator columns, and it is not stored in a pipeline.
