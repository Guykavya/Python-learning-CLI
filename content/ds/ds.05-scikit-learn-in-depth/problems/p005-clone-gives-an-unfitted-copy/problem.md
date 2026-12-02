# clone gives an unfitted copy

Chapter section 1. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
import numpy as np
from sklearn.base import clone
from sklearn.linear_model import Ridge

X = np.array([[0.0], [1.0], [2.0], [3.0]])
y = np.array([1.0, 3.0, 5.0, 7.0])

m = Ridge(alpha=3.0)
print(hasattr(m, "coef_"))
print(m.fit(X, y) is m)
print(hasattr(m, "coef_"))

c = clone(m)
print(hasattr(c, "coef_"), c.alpha)
c.set_params(alpha=0.5)
print(m.alpha, c.alpha)
```

`clone` copies the **parameters** (the constructor arguments) and nothing that was learned. Learned attributes end in an underscore (`coef_`).

## Example

For `m = Ridge()` that was never fitted, `hasattr(m, "coef_")` prints `False`.

## After you answer

- Why does a cross-validation or grid search clone the model for every fold instead of re-using one object?
