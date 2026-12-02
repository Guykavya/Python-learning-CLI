# Fit, transform, predict

Chapter section 1. Every scikit-learn model follows one contract: **learn on training rows with `fit`, then apply with `predict`**.

Write `fit_and_predict(model, X_train, y_train, X_test)`. It must:

- fit `model` on the training rows **once**,
- return the predictions for `X_test` (a one-dimensional NumPy array).

The model is passed in, so the tests can use a model that counts how often it is fitted and which rows it sees. Do not create your own model and do not fit on the test rows.

## Example

```text
model = LinearRegression()
fit_and_predict(model, X_train, y_train, X_test)   ->  array([4.1, 7.9, ...])   one value per test row
```
