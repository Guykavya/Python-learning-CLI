## Hint 1

Observed agreement is easy. For the expected agreement, ask: if the two labellers picked labels independently with their own frequencies, how often would they agree on label `L`? Sum over all labels that occur in either list.

## Hint 2

```text
labels = set(a) | set(b);  expected = sum((a.count(l)/n) * (b.count(l)/n) for l in labels)
return 1.0 if expected == 1 else (observed - expected) / (1 - expected)
```
