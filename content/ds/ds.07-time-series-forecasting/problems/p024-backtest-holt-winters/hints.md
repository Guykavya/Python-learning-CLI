## Hint 1

Three steps: transform, fit, transform back. Which function undoes `np.log`? What type does `fit.forecast(h)` return, and what should your function return?

## Hint 2

```text
model = ExponentialSmoothing(np.log(y_train), trend="add", damped_trend=True, seasonal="add",
                             seasonal_periods=7, initialization_method="estimated")
fit = model.fit()
return np.exp(fit.forecast(h)) as an array
```
