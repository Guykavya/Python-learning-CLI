## The bugs

1. **Different case sets**: the means are taken over each run's own cases, so extra or missing cases change the "difference". Pair by id: the shared ids are the only cases both systems answered.
2. **Ties as improvements**: `new >= base` counts unchanged questions as better, which inflates `improved` (and hides that most questions did not change). Only a strict increase is an improvement.
3. **One-sided p-value**: the tail alone answers "is the new system better?", but the question you ask in an evaluation is "is it different?", and halving the p-value turns 7 against 1 (p = 0.070) into a false "better".

## Code

```python
import math


def tail(n, k):
    """P(X <= k) for X ~ Binomial(n, 1/2)."""
    return sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n


def compare_runs(base, new):
    ids = sorted(set(base) & set(new))
    diff = sum(new[i] - base[i] for i in ids) / len(ids) if ids else 0.0
    improved = sum(1 for i in ids if new[i] > base[i])
    worsened = sum(1 for i in ids if new[i] < base[i])
    ties = len(ids) - improved - worsened
    changed = improved + worsened
    p = min(1.0, 2 * tail(changed, min(improved, worsened))) if changed else 1.0
    verdict = "better" if p < 0.05 and improved > worsened else "worse" if p < 0.05 and worsened > improved else "unclear"
    return {"n": len(ids), "unmatched": sorted(set(base) ^ set(new)), "improved": improved, "worsened": worsened, "ties": ties,
            "diff": diff, "p_value": p, "verdict": verdict}
```

## Cost

`O(n)`.

## Another way

The chapter's `compare_runs` adds a bootstrap interval for the size of the difference and refuses runs with different dataset fingerprints (problem p023). The sign test tells you whether a difference is real; the interval tells you whether it is big enough to care.
