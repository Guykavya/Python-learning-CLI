# Why scaling fixes the valley

Chapter sections 2.4 and 2.5. The numbers below are **real**: they were measured on the chapter's `X_lin, y_lin` data while writing this
problem. `epochs` is how many gradient-descent steps ran (5,000 was the cap). `cond` is the condition number of `X̃ᵀX̃ / n`, a measure
of how stretched the loss valley is (1 = a perfectly round bowl).

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
experiments = [
    ("raw columns", 0.0002, 5000, 257300.0, "cap"),
    ("standardised", 0.1, 119, 1.061, "ok"),
    ("min-max scaled", 0.5, 1759, 163.1, "ok"),
    ("min-max scaled", 0.9, 801, 163.1, "diverged"),
]

def label(epochs, cond, status):
    if status == "diverged":
        return "step too big"
    if cond > 100 and epochs >= 1000:
        return "slow valley"
    if cond <= 10:
        return "round bowl"
    return "in between"

for name, lr, epochs, cond, status in experiments:
    print(f"{name} lr={lr}: {label(epochs, cond, status)} ({epochs} epochs, cond {cond:g})")
print("speed-up from standardising:", experiments[0][2] // experiments[1][2], "times fewer epochs (at least)")
```

Formatting reminder: `{x:g}` drops trailing zeros and switches to `e` notation from 1e6 up, so `257300.0` prints as `257300` and `1.061` as `1.061`.

## Example

A line for an experiment `("x", 0.1, 50, 2.0, "ok")` would read `x lr=0.1: round bowl (50 epochs, cond 2)`.

## After you answer

- Why does a larger step make the min-max run **diverge** instead of finishing sooner?
- Why is "at least" in the last line honest?
