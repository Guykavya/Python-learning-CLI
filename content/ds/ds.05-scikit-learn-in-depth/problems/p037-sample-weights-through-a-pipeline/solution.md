## Approach

Extra keyword arguments of `Pipeline.fit` are routed with the same `step__name` convention as parameters: `ridge__sample_weight` goes to the `fit` of the step called `ridge`. `fit` returns the pipeline itself.

## Code

```python
def fit_weighted(pipe, X, y, w):
    return pipe.fit(X, y, ridge__sample_weight=w)
```

## Cost

Same as an unweighted fit.

## Another way

Newer scikit-learn can route metadata with `set_config(enable_metadata_routing=True)` and `set_fit_request(...)`; the `step__param` form is simpler and works everywhere.

Watch out: a `StandardScaler` earlier in the pipeline would **not** be weighted unless you pass `standardscaler__sample_weight` too, so a weight of 0 would still move the scaler's mean. The tests use a stateless first step to keep the comparison exact.
