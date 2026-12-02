# A transformer that learns: rare categories

Chapter section 6. Write `RareGrouper(min_count=50, other="other")`. Its `fit` learns which categories are **frequent in the training data**; its `transform` relabels everything else.

- `fit(X)` gets a DataFrame of text columns. For each column, a category is *frequent* if it occurs **at least `min_count` times** in `X`. Store what you learn in an attribute whose name **ends with an underscore** (for example `frequent_`), and return `self`.
- `transform(X)` returns a copy of the DataFrame where every value that is not frequent (including a **never-seen** value and a **missing** value) is replaced by `other`.
- `__init__` only stores `min_count` and `other`. `get_feature_names_out()` returns the input column names.
- Calling `transform` before `fit` must raise `sklearn.exceptions.NotFittedError` (use `check_is_fitted`).

## Example

```text
fit on  city: Delhi x120, Pune x80, Goa x3          (min_count=50)
transform  ["Delhi", "Goa", "Atlantis", NaN]  ->  ["Delhi", "other", "other", "other"]
```
