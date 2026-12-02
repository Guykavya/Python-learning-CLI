# The naive comparison lies

Chapter section 1. For every customer there are two **potential outcomes**: `Y(1)`, the spend if they use the new feature, and `Y(0)`, the spend if they do not. We only ever see one of them. Here, in a teaching example, we know both. The feature's true effect is **+2 for everybody**, but the **heavy spenders** are the ones who adopt it.
Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import numpy as np

y0 = np.array([10, 12, 11, 13, 40, 45, 42, 44], dtype=float)       # spend without the feature
y1 = y0 + 2                                                         # spend with the feature
adopt = np.array([0, 0, 0, 0, 1, 1, 1, 1])                          # the four heaviest users adopted it
observed = np.where(adopt == 1, y1, y0)

true_ate = (y1 - y0).mean()
naive = observed[adopt == 1].mean() - observed[adopt == 0].mean()
print("true average effect:", true_ate)
print("mean y0 of adopters:", y0[adopt == 1].mean(), "| of non-adopters:", y0[adopt == 0].mean())
print("naive difference:", naive)
print("part of it that is NOT the effect:", naive - true_ate)
```

## Example

If two users have `y0 = [10, 20]`, adopt only the second, and the effect is +1, the observed values are `[10, 21]` and the naive difference is `21 − 10 = 11`, of which only 1 is the effect.

## After you answer

What would a coin flip deciding who adopts do to the "mean y0 of adopters" and "of non-adopters", and why does that fix the problem?
