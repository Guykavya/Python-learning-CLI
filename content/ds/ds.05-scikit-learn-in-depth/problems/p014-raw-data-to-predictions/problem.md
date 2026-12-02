# Raw data to predictions

The module's learning outcome: **one pipeline object that goes from raw data to predictions.**

Write `full_pipeline()` that returns an unfitted `Pipeline` whose input is the **raw** listings table (the 11 columns below) and whose output is the predicted price in lakh.

```text
numeric:     year, mileage_km, engine_cc, owners         (missing values exist)
categorical: brand, model, fuel, transmission, city      (missing values exist; new values can appear)
ignore:      listed_on, description                      (text and dates: not used here)
```

Requirements:

- gaps are filled **inside** the pipeline (median / most frequent), numbers are scaled, categories are one-hot encoded with unknown values ignored;
- the last step is a `Ridge` model;
- `pipe.fit(raw_train, price)` and `pipe.predict(raw_test)` must work on DataFrames that have missing values and brand-new category values, without any preparation outside the pipeline.

The tests also check that the pipeline beats `DummyRegressor` clearly in cross-validation.

## Example

```text
pipe = full_pipeline()
pipe.fit(X_train, y_train)
pipe.predict(X_new)          # X_new may contain a city that was never seen and NaN mileage
```
