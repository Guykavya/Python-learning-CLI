# Trace a nucleus cut

Chapter section 4.3. The program below applies the top-p filter of the chapter to a six-token distribution. Hand-trace it and write **every line it prints**, in order, in `answer.txt`.

```python
def top_p_filter(dist, p):
    keep, total = {}, 0.0
    for w, pr in sorted(dist.items(), key=lambda kv: -kv[1]):
        keep[w] = pr
        total += pr
        if total >= p:
            break
    z = sum(keep.values())
    return {w: pr / z for w, pr in keep.items()}

dist = {"a": 0.40, "b": 0.30, "c": 0.15, "d": 0.08, "e": 0.05, "f": 0.02}
for p in (0.8, 0.4):
    kept = top_p_filter(dist, p)
    print(p, len(kept), "kept:", {w: round(x, 2) for w, x in kept.items()})
```

## Example

For `p = 0.3` the first token `a` already gives a running total of `0.40 ≥ 0.3`, so only `a` survives and its renormalised probability is `0.40 / 0.40 = 1.0`.

## After you answer

Why does the nucleus for `p = 0.8` have **three** tokens although only `0.80` is asked for? What happens to the probability of `a` after the cut?
