## Hint 1

Which rows may the scaler look at while it learns? Which rows does it transform?

## Hint 2

```text
SCALERS = {"standard": StandardScaler, "minmax": MinMaxScaler, "robust": RobustScaler}
s = SCALERS[kind]().fit(X_train)
return s.transform(X_train), s.transform(X_test)
```
