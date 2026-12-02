# Remainder and dropped columns

Chapter section 5. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

df = pd.DataFrame({
    "a": ["x", "y", "x", "y"],
    "b": [1.0, 2.0, 3.0, 4.0],
    "c": [10.0, 20.0, 30.0, 40.0],
    "d": [0, 1, 0, 1],
})

parts = [("sc", StandardScaler(), ["c"]), ("oh", OneHotEncoder(sparse_output=False), ["a"])]

drop = ColumnTransformer(parts)
out = drop.fit_transform(df)
print(drop.get_feature_names_out().tolist(), out.shape)

keep = ColumnTransformer(parts, remainder="passthrough")
out = keep.fit_transform(df)
print(keep.get_feature_names_out().tolist(), out.shape)
print(out[0].tolist())
```

Reminders: the output columns follow the **order of the transformers** in the list, not the order of the columns in the table. The remainder columns (the ones named by no transformer) come last, in table order. The last line prints the first output row, `[scaled c, x-flag, y-flag, b, d]`, with full float precision. `StandardScaler` on `c = 10, 20, 30, 40` turns `10` into `-1.3416407864998738` (mean 25, standard deviation `sqrt(125) = 11.1803...`).

## Example

With `ColumnTransformer([("oh", OneHotEncoder(sparse_output=False), ["a"])])` on this table the printed names are `['oh__a_x', 'oh__a_y']` and the shape is `(4, 2)`.

## After you answer

- Which columns did the first transformer silently throw away, and how would you have noticed in a real project?
