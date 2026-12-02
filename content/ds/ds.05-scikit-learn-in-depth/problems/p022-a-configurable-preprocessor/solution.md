## Approach

A list of `(name, transformer, columns)` triples is just data, so it can be built with ordinary `if` statements. The text column is given as a **string** (a 1-D column), because text vectorisers expect one column of documents, not a table.

## Code

```python
def make_prep(*, age=False, text=False, poly=False, target_encode=False):
    parts = [
        ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), NUM),
        ("low", make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore")), LOW),
    ]
    if target_encode:
        parts.append(("model_te", TargetEncoder(target_type="continuous", random_state=0), ["model"]))
    else:
        parts.append(("model_ohe", OneHotEncoder(handle_unknown="ignore", min_frequency=0.01), ["model"]))
    if age:
        parts.append(("age", make_pipeline(CarAge(), SimpleImputer(strategy="median"), StandardScaler()), ["year", "listed_on", "mileage_km"]))
    if text:
        parts.append(("text", TfidfVectorizer(ngram_range=(1, 2), min_df=10), "description"))
    if poly:
        parts.append(("poly", make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                            PolynomialFeatures(degree=2, include_bias=False)), ["year", "mileage_km", "owners"]))
    return ColumnTransformer(parts, remainder="drop", sparse_threshold=0)
```

## Cost

Building is free; the cost is in `fit`: the tf-idf vocabulary and the polynomial expansion dominate.

## Another way

Keep every branch as a separate function (`num_branch()`, `text_branch()`) so each can be tested alone.
