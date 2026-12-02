# A stateless transformer: car age

Chapter section 6. Write a transformer class `CarAge` that turns two raw columns into two features. It learns nothing (it is *stateless*), but it still lives in a class so that it can sit inside a `Pipeline` or `ColumnTransformer`.

- `CarAge(reference_year=2024)` stores the argument (and does nothing else in `__init__`).
- It receives a DataFrame with the columns `year` and `mileage_km`.
- `transform` returns a DataFrame (same index) with two columns:
  - `age` = `reference_year - year`, never below 0;
  - `km_per_year` = `mileage_km / max(age, 1)` (a missing mileage stays missing).
- `fit` returns `self`. `get_feature_names_out()` returns `["age", "km_per_year"]`.
- Inherit from `TransformerMixin` **first**, then `BaseEstimator`: you then get `fit_transform`, `get_params`, `set_params` and `clone` for free.

## Example

```text
year 2019, mileage 46100, reference_year 2024   ->   age 5, km_per_year 9220.0
year 2025 (a car from the future), reference 2024 ->   age 0, km_per_year = mileage / 1
```
