## Hint 1

Write the regression: the response is `y[1:]`, the two columns are a column of ones and `y[:-1]`. What do the two coefficients of `lstsq` mean?

## Hint 2

```text
fit:      X = [ones(n-1), y[:-1]];  (c, phi) = lstsq(X, y[1:])
forecast: mu = c / (1 - phi);  forecast_k = mu + phi**k * (last - mu)        for k = 1..h
```
