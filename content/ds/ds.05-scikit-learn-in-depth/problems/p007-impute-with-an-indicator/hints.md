## Hint 1

Which argument of `SimpleImputer` adds the "was it missing?" columns? On which rows is the median learned?

## Hint 2

```text
imp = SimpleImputer(strategy="median", add_indicator=True)
imp.fit(X_train)
return imp.transform(X_train), imp.transform(X_test)
```
