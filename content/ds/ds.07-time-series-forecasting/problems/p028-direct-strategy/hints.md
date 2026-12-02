## Hint 1

For horizon `k` the last usable time `t` is the one whose target `y[t + k]` is still the last observation. What range of `t` is that, and how many pairs? Why can a single model not be reused for two horizons?

## Hint 2

```text
last = y[n - n_lags:]                       the features at the origin
for k in 1..h:
    ts = range(n_lags - 1, n - k)           (t + k <= n - 1)
    X = [y[t - n_lags + 1 : t + 1] for t in ts];  target = y[ts + k]
    model = make_model().fit(X, target);  forecast_k = model.predict(last)
```
