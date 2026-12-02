## Approach

Slicing a pipeline returns a new pipeline of the selected steps that **shares the fitted steps**: nothing is refitted. `get_feature_names_out` on it asks every step in turn to rename the columns.

## Code

```python
def feature_names(pipe):
    return list(pipe[:-1].get_feature_names_out())
```

## Cost

Constant (a list of names).

## Another way

`pipe.named_steps["columntransformer"].get_feature_names_out()` when you know the step name.
