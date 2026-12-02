## Approach

During `fit` the wrapper applies `func` to `y`, fits a clone of `regressor` on the result; during `predict` it applies `inverse_func` to the model's output. The user only ever sees prices.

## Code

```python
import numpy as np
from sklearn.compose import TransformedTargetRegressor


def log_target_model(base):
    return TransformedTargetRegressor(regressor=base, func=np.log1p, inverse_func=np.expm1)
```

## Cost

Two cheap element-wise passes over the target.

## Another way

`TransformedTargetRegressor(regressor=base, transformer=PowerTransformer())` learns the transformation from the data instead of fixing it.

One trap from the chapter: the wrapper transforms **only the target**. A feature step inside `base` (for example a target encoder) still sees the raw price.
