## Approach

An ablation table is a loop over models with everything else held fixed: same data, same folds, same metric. The `**{s: True}` trick turns a switch name into a keyword argument.

## Code

```python
from sklearn.model_selection import cross_val_score


def ablation(make_model, X, y, switches, cv):
    def mae(model):
        return float(-cross_val_score(model, X, y, cv=cv, scoring="neg_mean_absolute_error").mean())

    out = {"base": mae(make_model())}
    for s in switches:
        out[s] = mae(make_model(**{s: True}))
    return out
```

## Cost

`1 + len(switches)` cross-validations.

## Another way

Return the per-fold scores as well and compare each idea to the base with a paired difference and its standard error (problem 29): a difference smaller than the fold-to-fold noise is not evidence.
