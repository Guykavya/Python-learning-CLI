## Approach

Partial dependence ignores the other columns' relation to the feature: it forces the value in every row and keeps all other columns as they are, then averages. That is why it can show cars that never exist (a 2008 car with 5,000 km).

## Code

```python
import numpy as np


def pd_curve(pipe, X, feature, grid):
    out = []
    for v in grid:
        Xv = X.copy()
        Xv[feature] = v
        out.append(float(np.mean(pipe.predict(Xv))))
    return np.array(out)
```

## Cost

`len(grid)` predictions of the whole table.

## Another way

`sklearn.inspection.partial_dependence(..., custom_values=...)` (it refuses integer columns: convert them to float first) or `PartialDependenceDisplay`; ICE curves (`kind="individual"`) keep one curve per row and show whether the average hides different shapes.
