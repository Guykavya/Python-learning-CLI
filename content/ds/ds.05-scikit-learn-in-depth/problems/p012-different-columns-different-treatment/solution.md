## Approach

Each branch is a pipeline: first fill the gaps, then transform. The `ColumnTransformer` slices the columns, runs the branches and glues the outputs side by side. Columns not named anywhere are dropped (the default `remainder="drop"`).

## Code

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def make_preprocessor(num_cols, cat_cols):
    num = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    cat = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    return ColumnTransformer([("num", num, list(num_cols)), ("cat", cat, list(cat_cols))])
```

## Cost

Linear in rows times columns; the width is the number of numeric columns plus the number of category levels.

## Another way

`SimpleImputer(strategy="constant", fill_value="missing")` in the categorical branch keeps "missing" as its own level, which is better when missingness carries information.
