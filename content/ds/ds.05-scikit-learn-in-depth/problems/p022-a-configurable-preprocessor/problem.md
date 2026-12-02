# A configurable preprocessor

Chapter section 7.2. To measure feature ideas **one at a time** you need one preprocessor with switches. Write `make_prep(*, age=False, text=False, poly=False, target_encode=False)` that returns an unfitted `ColumnTransformer` built from these branches:

| branch | when | columns | what it does |
|---|---|---|---|
| `"num"` | always | `year, mileage_km, engine_cc, owners` | `SimpleImputer(strategy="median", add_indicator=True)`, then `StandardScaler` |
| `"low"` | always | `brand, fuel, transmission, city` | `SimpleImputer(strategy="most_frequent")`, then `OneHotEncoder(handle_unknown="ignore")` |
| `"model_ohe"` | `target_encode=False` | `model` | `OneHotEncoder(handle_unknown="ignore", min_frequency=0.01)` |
| `"model_te"` | `target_encode=True` | `model` | `TargetEncoder(target_type="continuous", random_state=0)` (**instead of** `model_ohe`) |
| `"age"` | `age=True` | `year, listed_on, mileage_km` | `CarAge()`, median imputer, `StandardScaler` |
| `"text"` | `text=True` | the single column **name** `"description"` | `TfidfVectorizer(ngram_range=(1, 2), min_df=10)` |
| `"poly"` | `poly=True` | `year, mileage_km, owners` | median imputer, `StandardScaler`, `PolynomialFeatures(degree=2, include_bias=False)` |

Use `remainder="drop"` and `sparse_threshold=0` (so the output is a dense array). The class `CarAge` from the chapter is already in `solution.py`.

## Example

```text
make_prep()                      -> num + low + model_ohe
make_prep(age=True, text=True)   -> adds 2 age columns and the tf-idf columns
```
