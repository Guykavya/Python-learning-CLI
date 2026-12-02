# Double-underscore parameters

Chapter section 1. A `Pipeline` exposes the parameters of its steps as `step__parameter`, for example `ridge__alpha`.

Write `set_alpha(pipe, value)` for a pipeline whose last step is named `"ridge"`. It must:

- set `ridge__alpha` to `value` with `set_params`,
- change **that** pipeline object (not a copy) and return it.

A `clone` made before the call is a separate object and must keep the old value. If the pipeline has no step called `ridge`, let scikit-learn raise its own `ValueError`.

## Example

```text
pipe = make_pipeline(StandardScaler(), Ridge(alpha=1.0))     # steps are named "standardscaler", "ridge"
set_alpha(pipe, 10.0)
pipe.get_params()["ridge__alpha"]   ->  10.0
```
