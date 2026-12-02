# Select columns by type

Chapter section 5. Typing column names by hand breaks the day someone adds a column. `make_column_selector` picks columns **by their dtype when `fit` runs**.

Write `make_preprocessor_auto()` (no arguments) that returns an unfitted `ColumnTransformer` with two branches:

- `"num"`: all **numeric** columns (`dtype_include=np.number`): median imputer, then `StandardScaler`;
- `"cat"`: all **non-numeric** columns (`dtype_exclude=np.number`): most-frequent imputer, then `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`.

Nothing is dropped, nothing is named by hand.

## Example

```text
fitted on columns year (int), mileage_km (float), brand (text)   -> 2 numeric + one-hot brand
the same function fitted on a table that also has `age` (float) and `colour` (text)
                                                                 -> picks up both, no code change
```
