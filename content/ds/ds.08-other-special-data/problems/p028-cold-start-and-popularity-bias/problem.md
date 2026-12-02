# Cold start and popularity bias

Chapter section 13.3. A recommender can be accurate and still show the same few items to everybody. Two numbers describe the **exposure**: the **coverage** (the share of the catalogue that is ever recommended) and the **Gini coefficient** of the exposure counts (0 = every item shown equally often, near 1 = all slots on a few items).
A catalogue of 8 items (ids 0 to 7); four users each get a list of 3 items. Hand-trace the program and write **every line it prints**, in order, in `answer.txt` (three decimals where shown).

```python
import numpy as np

lists = {"u1": [0, 1, 2], "u2": [0, 1, 3], "u3": [0, 1, 2], "u4": [0, 2, 4]}
n_items = 8

def gini(x):
    x = np.sort(np.asarray(x, float))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))

exposure = np.zeros(n_items, dtype=int)
for items in lists.values():
    for i in items:
        exposure[i] += 1
print("exposure counts:", exposure.tolist())
print(f"coverage: {np.count_nonzero(exposure) / n_items:.3f}")
print(f"gini of exposure: {gini(exposure):.3f}")
print(f"share of slots on the 2 most shown items: {np.sort(exposure)[-2:].sum() / exposure.sum():.3f}")
```

## Example

For exposure `[2, 0]` the coverage is `1/2 = 0.500`. The sorted counts are `[0, 2]`, `n = 2`; the Gini sum is `(2·1 − 3)·0 + (2·2 − 3)·2 = 2`, divided by `n · sum = 4`: `0.500`.

## After you answer

Item 0 was recommended to everyone. Name two things a re-ranker could do to raise the coverage, and say what each costs in offline accuracy.
