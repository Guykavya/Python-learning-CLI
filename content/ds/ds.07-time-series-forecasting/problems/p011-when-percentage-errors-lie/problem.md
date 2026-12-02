# When percentage errors lie

Chapter section 4.3. An item sells 100 units on most days and **1 unit** on one day. Two forecasts are compared. Hand-trace the program and write **every line it prints**, in
order, in `answer.txt`.

```python
import numpy as np

actual = np.array([100.0, 1.0, 100.0, 100.0])
forecasts = {
    "A": np.array([100.0, 3.0, 100.0, 100.0]),       # perfect except the 1-unit day, where it says 3
    "B": np.array([60.0, 1.0, 140.0, 60.0]),         # perfect on the 1-unit day, far off on the others
}

def mae(a, f):
    return np.mean(np.abs(a - f))

def mape(a, f):
    return np.mean(np.abs(a - f) / a)

def smape(a, f):
    return np.mean(2 * np.abs(a - f) / (np.abs(a) + np.abs(f)))

scores = {name: (mae(actual, f), mape(actual, f), smape(actual, f)) for name, f in forecasts.items()}
for name, (a, b, c) in scores.items():
    print(f"{name}: MAE {a:.3f} MAPE {b:.3f} sMAPE {c:.3f}")
for i, metric in enumerate(["MAE", "MAPE", "sMAPE"]):
    print(f"best by {metric}: {min(scores, key=lambda n: scores[n][i])}")
```

## Example

For actual `[10, 20]` and forecast `[11, 18]`: `mae = 1.5`, `mape = (0.1 + 0.1) / 2 = 0.1`.

## After you answer

A 2-unit miss on a 1-unit day costs MAPE `2.0` (200%), but a 40-unit miss on a 100-unit day only `0.4`. Which forecast would you rather have in a warehouse, and which
metric agrees with you?
