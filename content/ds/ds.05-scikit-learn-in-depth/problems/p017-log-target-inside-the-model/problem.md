# Log target inside the model

Chapter section 5. Prices are skewed, so a linear model often works better on `log(1 + price)`. Doing the transformation by hand is a trap: it is easy to forget to undo it at prediction time. `TransformedTargetRegressor` makes the model **take prices in and give prices out** while it learns on the log scale.

Write `log_target_model(base)` that wraps the regressor `base` (a pipeline or a model) in a `TransformedTargetRegressor` with `func=np.log1p` and `inverse_func=np.expm1`, and returns it unfitted.

## Example

```text
model = log_target_model(Ridge())
model.fit(X, price_in_lakh)
model.predict(X_new)          # prices in lakh, not logs
```
