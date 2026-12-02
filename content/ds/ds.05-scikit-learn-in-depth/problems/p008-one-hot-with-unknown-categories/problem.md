# One-hot with unknown categories

Chapter section 3. Tomorrow's data will contain a city that was never in the training table. A default `OneHotEncoder` then **raises an error** and the service crashes.

Write `encode(train_col, test_col)` for two lists of strings. Fit a `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` on the training values (as a one-column table) and return `(train_matrix, test_matrix, categories)`, where `categories` is the list of learned category names in the encoder's order (sorted). A category that was not in the training data becomes a row of **all zeros**.

## Example

```text
encode(["Pune", "Delhi", "Pune"], ["Delhi", "Goa"])
  categories   ["Delhi", "Pune"]
  train        [[0,1], [1,0], [0,1]]
  test         [[1,0], [0,0]]           # "Goa" is unknown: all zeros
```
