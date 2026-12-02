# Different columns, different treatment

Chapter section 5. Numbers and categories need different preparation. A `ColumnTransformer` applies one pipeline to some columns and another to the rest.

Write `make_preprocessor(num_cols, cat_cols)` that returns an **unfitted** `ColumnTransformer` that

- for the numeric columns: fills missing values with the **median**, then applies `StandardScaler`;
- for the categorical columns: fills missing values with the **most frequent** value, then `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`;
- **drops** every other column.

Name the two branches `"num"` and `"cat"`. After `fit_transform` the result has one column per numeric column plus one column per category level, and no missing values.

## Example

```text
make_preprocessor(["year", "mileage_km"], ["fuel"]).fit_transform(cars)   # 2 numeric + 4 fuel levels = 6 columns
```
