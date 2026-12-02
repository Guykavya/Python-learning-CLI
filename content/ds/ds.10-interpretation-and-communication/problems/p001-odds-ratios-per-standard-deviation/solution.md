## Approach

Raising `x_j` by `sd_j` adds `w_j · sd_j` to the log-odds, which multiplies the odds by `exp(w_j · sd_j)`. This is the same number a model trained on standardised features reports as `exp(coef)`, but you keep the original, readable model.

## Code

```python
import numpy as np


def odds_ratio_table(model, X, names):
    X = np.asarray(X, dtype=float)
    sd = X.std(axis=0)
    w = model.coef_[0]
    return {n: float(np.exp(w[j] * sd[j])) for j, n in enumerate(names)}
```

## Cost

One pass over `X`.

## Another way

Fit the model inside `make_pipeline(StandardScaler(), LogisticRegression())` and take `exp(coef_)` directly (the chapter's way). The chapter's table: one standard deviation more utilisation multiplies the odds of default by 2.46. Remember the cautions: it is "holding the other features fixed", it describes the **model**, not a causal effect, and correlated features share their credit unstably.
