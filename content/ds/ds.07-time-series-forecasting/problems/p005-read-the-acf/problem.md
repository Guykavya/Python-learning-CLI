# Read the ACF

Chapter sections 3.1 and 3.2. Four series were simulated (300 values each) and their autocorrelations at lags 1 to 8 were measured and rounded to two decimals. The
program applies a **rule of thumb** for naming the pattern. Hand-trace it and write **every line it prints**, in order, in `answer.txt`.

```python
acfs = {
    "series A": [0.01, -0.04, 0.07, 0.02, 0.01, 0.02, -0.01, -0.13],
    "series B": [0.98, 0.96, 0.96, 0.95, 0.94, 0.93, 0.92, 0.91],
    "series C": [0.40, -0.24, -0.60, -0.61, -0.24, 0.40, 0.89, 0.39],
    "series D": [0.97, 0.93, 0.89, 0.86, 0.82, 0.78, 0.75, 0.71],
}                                                     # lags 1, 2, ..., 8

def label(a):
    lag6, lag7, lag8 = a[5], a[6], a[7]
    if max(abs(v) for v in a) < 0.2:
        return "white noise"
    if lag7 >= 0.5 and lag7 > lag6 and lag7 > lag8:
        return "weekly pattern"
    if lag8 >= 0.9:
        return "trend"
    if a[0] >= 0.9:
        return "random walk"
    return "something else"

for name, a in acfs.items():
    print(f"{name}: {label(a)} (lag 1 = {a[0]:.2f}, lag 7 = {a[6]:.2f})")
```

The rules are checked **in order**; the first one that is true decides. Remember that the list starts at lag 1, so `a[6]` is lag 7.

## Example

A list `[0.05, 0.1, 0.0, -0.1, 0.02, 0.03, 0.0, 0.05]` has no value with `|v| >= 0.2`, so it prints `white noise (lag 1 = 0.05, lag 7 = 0.00)` with its own name in front.

## After you answer

Series B (a trend) and series D (a random walk) both have a high autocorrelation at every lag. Which difference does the rule use, and how would you tell them apart
more reliably?
