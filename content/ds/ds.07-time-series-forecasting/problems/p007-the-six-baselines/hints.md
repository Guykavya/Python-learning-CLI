## Hint 1

Four of the six use the last `m` values or last `weeks · m` values. What does `np.asarray(y_train)[-m:]` give, and how do you make step `k` pick the right one when `h` is larger than `m`?

## Hint 2

```text
snaive:  last = y[-m:];  forecast[k] = last[k % m]            (k = 0..h-1)
drift:   slope = (y[-1] - y[0]) / (n - 1);  y[-1] + slope * [1..h]
savg:    y[-m*weeks:].reshape(weeks, m).mean(axis=0), then cycle like snaive
snaive_drift: snaive + mean(y[m:] - y[:-m]) * ((k - 1) // m + 1)   for k = 1..h
```
