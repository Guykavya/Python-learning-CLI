## Approach

`OneHotEncoder` expects a 2-D table, so a list becomes a one-column array with `reshape(-1, 1)`. `handle_unknown="ignore"` makes an unseen category all zeros. The learned categories are in `categories_`, a list with one array per input column.

## Code

```python
import numpy as np
from sklearn.preprocessing import OneHotEncoder


def encode(train_col, test_col):
    enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    a = enc.fit_transform(np.array(train_col, dtype=object).reshape(-1, 1))
    b = enc.transform(np.array(test_col, dtype=object).reshape(-1, 1))
    return a, b, [str(c) for c in enc.categories_[0]]
```

## Cost

One pass to learn the categories, one per transform; the matrix has one column per category.

## Another way

`pd.get_dummies` gives different columns for train and test as soon as a category is missing on one side: that is why the encoder object is used.

(In a real pipeline you also set `min_frequency` or `max_categories` to group rare levels.)
