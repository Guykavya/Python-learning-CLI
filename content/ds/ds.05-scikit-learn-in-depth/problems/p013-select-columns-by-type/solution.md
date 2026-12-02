## Approach

`make_column_selector` is a small object the transformer calls inside `fit`: it returns the column names that match. "Everything that is not a number" is safer than "object" because text columns can have several dtypes (`object`, `str`, `category`).

## Code

```python
import numpy as np
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def make_preprocessor_auto():
    num = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    cat = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    return ColumnTransformer([
        ("num", num, make_column_selector(dtype_include=np.number)),
        ("cat", cat, make_column_selector(dtype_exclude=np.number)),
    ])
```

## Cost

Same as a hand-written transformer; the selection happens once per `fit`.

## Another way

List the columns by hand (problem 12): more explicit and safer when a numeric column is really an identifier (a postcode stored as a number would be scaled).
