## Hint 1

Which attribute of the fitted results object holds the AIC? Why can AICs of models with different `d` not be compared (what changes in the data they are fitted to)?

## Hint 2

```text
check candidates non-empty and one single d
aics = {order: ARIMA(y, order=order, trend="n").fit().aic for order in candidates}
best = min(aics, key=aics.get)
return best, aics
```
