## Hint 1

Which scikit-learn class takes a regressor, a function and its inverse? Which NumPy pair of functions handles `log(1 + y)` safely at 0?

## Hint 2

```text
TransformedTargetRegressor(regressor=base, func=np.log1p, inverse_func=np.expm1)
```
