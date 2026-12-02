## Approach

Differentiate the two parts separately. The loss part sums `(p_i − y_i) x̃_i` over the rows and is multiplied by `C`. The penalty `½‖w‖²`
contributes `w` to the weights and nothing to the intercept.

## Code

```python
import numpy as np
from scipy import special


def logreg_grad(theta, X, y, C):
    theta = np.asarray(theta, float)
    Xt = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    p = special.expit(Xt @ theta)
    grad = C * Xt.T @ (p - np.asarray(y, float))
    grad[1:] += theta[1:]
    return grad
```

## Cost

`O(n·d)`.

## Another way

`scipy.optimize.check_grad(objective, grad, theta, ...)` returns the size of the difference between your gradient and finite differences:
a quick check for any gradient you write.
