# Holt-Winters by hand

Chapter section 7.2. Holt-Winters keeps three kinds of state: a **level** `l`, a **trend** `b` and **one seasonal value per position of the season** `s[0 … m−1]`. For an additive trend and additive
seasonality, with smoothing parameters `α`, `β`, `γ` in [0, 1], and for each observation `y_t` (`t = 0, 1, …`), using the states **before** the update:

```text
fitted_t = l + b + s[t % m]                                   the one-step forecast of y_t
l_new    = α (y_t − s[t % m]) + (1 − α)(l + b)
b_new    = β (l_new − l) + (1 − β) b
s[t % m] = γ (y_t − l − b) + (1 − γ) s[t % m]
(l, b)   = (l_new, b_new)
```

The start is given: `level0`, `trend0` and `season0` (`m` values, `season0[i]` belongs to the observations with `t % m == i`).

Write `holt_winters_additive(y, alpha, beta, gamma, m, level0, trend0, season0, h)` returning `(fitted, forecast)`:

- `fitted`: the array of the `n` one-step forecasts;
- `forecast`: `h` values for the days after the last observation: step `k = 1 … h` is `l + k·b + s[(n + k − 1) % m]` with the **final** states.

## Example (small enough to do by hand)

```text
y = [10, 22, 13], m = 2, alpha = 0.5, beta = 0.2, gamma = 0.5, level0 = 15, trend0 = 1, season0 = [-5, 5]
fitted   = [11, 21.4, 12.16]
final states: level 18.08, trend 1.044, season [-5.08, 5.3]
forecast (h = 4) = [24.424, 15.088, 26.512, 17.176]
```

The tests compare `fitted` with `statsmodels.tsa.holtwinters.ExponentialSmoothing(..., initialization_method="known").fit(optimized=False)` to 1e-8 and its **first six** forecast steps. (Its seventh step, the first that
reuses a seasonal value already forecast, differs from the textbook formula in this version, so the tests check the later steps with a property instead of with statsmodels.)
