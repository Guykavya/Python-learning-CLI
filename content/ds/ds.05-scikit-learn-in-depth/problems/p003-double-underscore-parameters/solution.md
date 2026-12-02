## Approach

`set_params` accepts nested names with a double underscore, and it changes the object in place. That is exactly what a grid search does for every candidate (on a clone).

## Code

```python
def set_alpha(pipe, value):
    pipe.set_params(ridge__alpha=value)
    return pipe
```

## Cost

Constant time.

## Another way

`pipe.named_steps["ridge"].set_params(alpha=value)` or `pipe["ridge"].alpha = value` change the same attribute, but `set_params` on the pipeline is the form that grid search uses and that raises a clear error for a wrong name.
