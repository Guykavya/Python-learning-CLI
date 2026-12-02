## Hint 1

Inside the loop, save the old `level`, `trend` and `s = season[t % m]` before changing anything: all three updates need the **old** values. Which update uses `new_level`?

## Hint 2

```text
for t, v in enumerate(y):
    s = season[t % m]
    fitted.append(level + trend + s)
    new_level = alpha*(v - s) + (1 - alpha)*(level + trend)
    new_trend = beta*(new_level - level) + (1 - beta)*trend
    season[t % m] = gamma*(v - level - trend) + (1 - gamma)*s
    level, trend = new_level, new_trend
forecast[k] = level + (k+1)*trend + season[(n + k) % m]
```
