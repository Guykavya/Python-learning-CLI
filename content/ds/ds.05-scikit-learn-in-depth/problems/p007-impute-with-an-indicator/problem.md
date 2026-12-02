# Impute with an indicator

Chapter section 3. In the used-car table `mileage_km` is missing more often for old cars, so **the fact of being missing carries information**. `SimpleImputer(add_indicator=True)` fills the gaps and also appends a 0/1 column for every input column that had gaps **in the training data**.

Write `impute(X_train, X_test)` for two DataFrames of numeric columns. Use `SimpleImputer(strategy="median", add_indicator=True)`, learn it from `X_train` only, and return `(train_array, test_array)` as NumPy arrays: the imputed columns first, then the indicator columns.

## Example

```text
train  mileage: 10, NaN, 30      ->  imputed 10, 20, 30   indicator 0, 1, 0      (median of 10 and 30 = 20)
test   mileage: NaN              ->  imputed 20           indicator 1             (the TRAIN median)
```
