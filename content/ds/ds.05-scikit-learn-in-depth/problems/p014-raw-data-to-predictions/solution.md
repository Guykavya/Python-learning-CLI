## Approach

Everything that learns (medians, means, category lists, coefficients) sits inside one object, so cross-validation refits all of it in every fold and a new table can be passed in raw.

## Code

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = ["year", "mileage_km", "engine_cc", "owners"]
CAT = ["brand", "model", "fuel", "transmission", "city"]


def full_pipeline():
    num = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    cat = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    prep = ColumnTransformer([("num", num, NUM), ("cat", cat, CAT)])
    return make_pipeline(prep, Ridge(alpha=1.0))
```

## Cost

Fitting is dominated by the Ridge solve on about 60 columns; prediction is one pass.

## Another way

Add a log-target wrapper (problem 17) and text features from `description` (chapter section 7): both improve the error further.
