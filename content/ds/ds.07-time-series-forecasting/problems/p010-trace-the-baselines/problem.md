# Trace the baselines

Chapter section 4.1. Ten days of sales, forecast the next three. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import numpy as np

y = np.array([10, 14, 13, 17, 21, 29, 24, 13, 16, 19], dtype=float)
actual = np.array([18, 22, 30], dtype=float)           # what really happened on days 11, 12, 13
h, m = 3, 7

naive = np.full(h, y[-1])
snaive = np.array([y[-m:][k % m] for k in range(h)])
slope = (y[-1] - y[0]) / (len(y) - 1)
drift = y[-1] + slope * np.arange(1, h + 1)

for name, f in [("naive", naive), ("seasonal naive", snaive), ("drift", drift)]:
    print(f"{name}: {f.tolist()} MAE {np.mean(np.abs(actual - f)):.3f}")
```

`list.tolist()` prints floats with a decimal point, for example `[19.0, 19.0, 19.0]`.

## Example

For `y = [1, 2, 3]` and `h = 2`, `naive` would be `[3.0, 3.0]` and the drift slope `(3 − 1) / 2 = 1`, so `drift = [4.0, 5.0]`.

## After you answer

Which baseline wins, and why does it win on this series?
