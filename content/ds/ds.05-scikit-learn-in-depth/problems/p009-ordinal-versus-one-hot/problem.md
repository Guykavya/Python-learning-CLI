# Ordinal versus one-hot

Chapter section 3. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
import numpy as np
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

size = np.array([["small"], ["large"], ["medium"], ["small"]], dtype=object)
colour = np.array([["red"], ["blue"], ["red"], ["green"]], dtype=object)

ordinal = OrdinalEncoder(categories=[["small", "medium", "large"]])
print(ordinal.fit_transform(size).ravel().tolist())

onehot = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
print(onehot.fit_transform(colour).tolist())
print(onehot.categories_[0].tolist())
print(onehot.transform(np.array([["pink"]], dtype=object)).tolist())
print(ordinal.transform(np.array([["large"]], dtype=object)).tolist())
```

Reminders: with an explicit `categories=` list the ordinal codes follow **your** order; without it the categories are sorted alphabetically. `OneHotEncoder` always sorts the categories. NumPy prints whole numbers inside `tolist()` as floats (`1.0`).

## Example

For `OrdinalEncoder(categories=[["a", "b"]])` and the column `["b", "a"]` the codes are `[1.0, 0.0]`.

## After you answer

- Why is the ordinal code fine for `size` and a bad idea for `colour` in a linear model?
