## Approach

Names come from everything before the model, numbers from the model. Sorting by `abs()` and then re-indexing keeps the signs.

## Code

```python
import pandas as pd


def named_coefficients(pipe):
    s = pd.Series(pipe[-1].coef_, index=list(pipe[:-1].get_feature_names_out()))
    return s.reindex(s.abs().sort_values(ascending=False).index)
```

## Cost

One sort of the coefficients.

## Another way

`s.sort_values(key=abs, ascending=False)` does it in one call.

Remember that coefficients of **scaled** columns are comparable with each other; one-hot coefficients are differences from the dropped/average level, and with correlated columns they are unstable (chapter section 11).
