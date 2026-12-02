# Pinball loss and coverage

Chapter section 10.1. A **quantile forecast** `q` of level `τ` is scored with the **pinball loss** `τ·(y − q)` if `y ≥ q` and `(1 − τ)·(q − y)` otherwise. A pair of quantile forecasts makes an **interval**, scored by its **coverage** (the share of actuals inside).
Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import numpy as np

def pinball(y, q, tau):
    d = np.asarray(y) - np.asarray(q)
    return float(np.mean(np.maximum(tau * d, (tau - 1) * d)))

def coverage(y, lo, hi):
    y = np.asarray(y)
    return float(np.mean((y >= np.asarray(lo)) & (y <= np.asarray(hi))))

y = [10, 20, 30, 40]
q10 = [12, 18, 25, 35]          # the 10% quantile forecasts
q90 = [15, 25, 35, 38]          # the 90% quantile forecasts

print("pinball at tau 0.1:", round(pinball(y, q10, 0.1), 3))
print("pinball at tau 0.9:", round(pinball(y, q90, 0.9), 3))
print("coverage of [q10, q90]:", coverage(y, q10, q90))
print("nominal coverage of that interval:", round(0.9 - 0.1, 1))
print("forecast 100, truth 120, tau 0.9:", pinball([120], [100], 0.9))
```

## Example

For `y = [5]`, `q = [3]`, `tau = 0.9`: `d = 2`, `max(0.9·2, −0.1·2) = 1.8`.

## After you answer

The interval is meant to be an 80% interval. What does the printed coverage say about it, and why is the pinball loss of a quantile forecast smallest at the true quantile?
