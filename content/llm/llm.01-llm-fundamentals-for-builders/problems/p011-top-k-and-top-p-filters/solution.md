## Approach

Sort once, cut, renormalise. Top-p adapts to the model's confidence: after a very confident token one or two tokens survive; after an uncertain spot many do (the chapter: p = 0.8 keeps five words after "the" and just one after "sat"). The tolerance makes the rule robust to floating-point sums such as `0.7 + 0.2`, which is `0.8999999999999999`.

## Code

```python
def _ordered(dist):
    return sorted(dist.items(), key=lambda kv: (-kv[1], kv[0]))


def _normalise(items):
    z = sum(p for _, p in items)
    return {t: p / z for t, p in items}


def top_k(dist, k):
    if k < 1:
        raise ValueError("k must be at least 1")
    return _normalise(_ordered(dist)[:k])


def top_p(dist, p):
    if not 0 < p <= 1:
        raise ValueError("p must be in (0, 1]")
    kept, total = [], 0.0
    for t, pr in _ordered(dist):
        kept.append((t, pr))
        total += pr
        if total >= p - 1e-9:
            break
    return _normalise(kept)
```

## Cost

`O(V log V)` for the sort.

## Another way

For a large vocabulary you would use a partial selection instead of a full sort; for a single draw you can avoid renormalising by sampling with a scaled random number. Real providers apply top-p and temperature in a fixed order; check the documentation of the one you use, and change one setting at a time.
