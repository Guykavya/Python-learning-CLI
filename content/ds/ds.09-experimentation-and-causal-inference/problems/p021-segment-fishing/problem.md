# Segment fishing

Chapter sections 7.4 and 7.5. A test with no overall effect is cut into 10 segments and the p-value of each is computed. Which segments "win" depends on the correction. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import numpy as np

segments = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]
p = np.array([0.001, 0.008, 0.012, 0.019, 0.03, 0.04, 0.09, 0.2, 0.5, 0.8])      # already sorted, one per segment

def holm(p, alpha=0.05):
    order = np.argsort(p)
    m = len(p)
    reject = np.zeros(m, dtype=bool)
    for rank, idx in enumerate(order):
        if p[idx] <= alpha / (m - rank):
            reject[idx] = True
        else:
            break
    return reject

def benjamini_hochberg(p, q=0.05):
    m = len(p)
    order = np.argsort(p)
    below = np.flatnonzero(p[order] <= np.arange(1, m + 1) / m * q)
    reject = np.zeros(m, dtype=bool)
    if len(below):
        reject[order[: below.max() + 1]] = True
    return reject

print("no correction:", [s for s, r in zip(segments, p < 0.05) if r])
print("Holm:", [s for s, r in zip(segments, holm(p)) if r])
print("Benjamini-Hochberg:", [s for s, r in zip(segments, benjamini_hochberg(p)) if r])
print("chance of at least one false positive among 10 null segments:", round(1 - 0.95 ** 10, 3))
```

Useful: Holm compares the sorted p-values with `0.05/10, 0.05/9, 0.05/8, …`; BH with `0.005, 0.010, 0.015, 0.020, 0.025, 0.030, …`. `0.95^10 = 0.5987`.

## Example

For `p = [0.01, 0.2]` and two segments: no correction rejects only the first (`0.01 < 0.05`); Holm: `0.01 <= 0.05/2 = 0.025` yes, `0.2 <= 0.05` no: the first.

## After you answer

Which of the three answers would you put in a report, and what is the status of the segments that survive only the uncorrected threshold?
