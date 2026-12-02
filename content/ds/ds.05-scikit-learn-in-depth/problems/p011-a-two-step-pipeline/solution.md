## Approach

A pipeline is a list of transformers followed by a final estimator. `make_pipeline` names the steps for you (lower-case class names).

## Code

```python
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def make_ridge_pipeline(alpha):
    return make_pipeline(StandardScaler(), Ridge(alpha=alpha))
```

## Cost

Building it costs nothing; fitting costs the sum of the steps.

## Another way

`Pipeline([("scale", StandardScaler()), ("model", Ridge(alpha=alpha))])` with names of your own choice.
