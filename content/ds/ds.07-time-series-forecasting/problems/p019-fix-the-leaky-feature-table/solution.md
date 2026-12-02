## What was wrong

- `roll7`: the window ends **today**, so it contains `s[t]`, the value we are trying to predict.
- `smooth`: a centred window of 5 reaches two days into the future.
- `growth`: `pct_change().shift(-1)` is tomorrow's change (it contains `s[t+1]`).
- `z`: the mean and standard deviation come from the **whole** series, including the future; they quietly encode where the series is going.
- `lag1` and `lag7` were fine.

## Code

```python
import pandas as pd


def make_features(s):
    lag1 = s.shift(1)
    return pd.DataFrame({
        "lag1": lag1,
        "lag7": s.shift(7),
        "roll7": s.shift(1).rolling(7).mean(),
        "smooth": s.shift(1).rolling(5).mean(),
        "growth": s.pct_change().shift(1),
        "z": (lag1 - lag1.expanding().mean()) / lag1.expanding().std(),
    })
```

## Cost

One pass per column.

## Another way

Wrap the table in the truncation test of p018 inside your own test suite so that a future edit cannot reintroduce a leak. Note how modest the damage looks: the leaky table gave 17.9 against an honest 25.8, "only" a 30% improvement on seasonal naive's 26.0: believable, and wrong.
