## Approach

Compare names first, then kinds of the columns that exist on both sides. Keep the order rules (training order, table order) so the report is stable and easy to read.

## Code

```python
from pandas.api.types import is_bool_dtype, is_numeric_dtype


def _kind(series):
    return "number" if is_numeric_dtype(series) and not is_bool_dtype(series) else "text"


def audit_inputs(model, X_new, train_kinds):
    train_cols = list(model.feature_names_in_)
    missing = [c for c in train_cols if c not in X_new.columns]
    unexpected = [c for c in X_new.columns if c not in train_cols]
    wrong = [c for c in train_cols if c in X_new.columns and _kind(X_new[c]) != train_kinds[c]]
    return {"missing": missing, "unexpected": unexpected, "wrong_kind": wrong, "ok": not (missing or unexpected or wrong)}
```

## Cost

Linear in the number of columns.

## Another way

Validate with a schema library (`pandera`, `pydantic`) at the edge of your service; the point here is the checks themselves. A real service also checks value ranges (a year of 20019) and the share of missing values.
