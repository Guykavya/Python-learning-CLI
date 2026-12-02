# Audit the inputs

Chapter section 13. Many silent errors come from a table that **looks** right but is not: a column was renamed, one was added, a number arrived as the text `"46,100"`. Write `audit_inputs(model, X_new, train_kinds)` that checks a new table **before** predicting.

- `model` is a fitted pipeline; its training columns are in `model.feature_names_in_` (in training order).
- `X_new` is a DataFrame.
- `train_kinds` maps each training column to `"number"` or `"text"`.

Return a dict:

```text
{"missing":    training columns that are not in X_new            (in training order),
 "unexpected": columns of X_new that the model never saw         (in X_new order),
 "wrong_kind": columns present in both whose kind changed        (in training order),
 "ok":         True only if all three lists are empty}
```

A column is a **number** if `pandas.api.types.is_numeric_dtype` says so (a `bool` column does not count as a number here: treat it as `"text"`). The order of the columns in `X_new` is **not** an error.

## Example

```text
training columns: year (number), mileage_km (number), brand (text)
X_new has: brand, year, mileage_km as text, colour
-> {"missing": [], "unexpected": ["colour"], "wrong_kind": ["mileage_km"], "ok": False}
```
