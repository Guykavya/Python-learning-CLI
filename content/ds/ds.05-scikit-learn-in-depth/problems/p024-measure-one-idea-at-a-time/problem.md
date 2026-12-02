# Measure one idea at a time

Chapter section 7.3. To know whether an idea helps you must test it **alone**, with the **same cross-validation folds** as the baseline. Write

```text
ablation(make_model, X, y, switches, cv)  ->  dict
```

- `make_model(**flags)` is a function you are given: `make_model()` returns the baseline estimator, `make_model(age=True)` the same estimator with one idea turned on. It returns a **fresh unfitted** estimator each time.
- `switches` is a list of switch names, for example `["brand", "fuel", "text"]`.
- `cv` is a list of `(train_index, test_index)` pairs (already made by the caller). Use it as it is for **every** model.
- Return a dict whose first key is `"base"` and then one key per switch, in the given order. Each value is the **mean absolute error** (positive, lower is better) over the folds of that model: the baseline, then the baseline with that **one** switch turned on (never two together).

## Example

```text
ablation(make_model, X, y, ["brand", "text"], cv)
   ->  {"base": 2.31, "brand": 1.87, "text": 2.30}       # "text" did not help
```
