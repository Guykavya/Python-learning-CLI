## Approach

`fit` has nothing to learn, so it returns `self`. `transform` is a pure function of the rows. The class gives it a place in a pipeline and makes the reference year a tunable parameter.

## Code

```python
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class CarAge(TransformerMixin, BaseEstimator):
    def __init__(self, reference_year=2024):
        self.reference_year = reference_year

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        age = (self.reference_year - X["year"]).clip(lower=0)
        return pd.DataFrame({"age": age, "km_per_year": X["mileage_km"] / age.clip(lower=1)}, index=X.index)

    def get_feature_names_out(self, input_features=None):
        return np.array(["age", "km_per_year"], dtype=object)
```

## Cost

Two vector operations on the columns.

## Another way

`FunctionTransformer(func, feature_names_out=...)` wraps a plain function when you do not need parameters; a class is better when you do (here the reference year).
