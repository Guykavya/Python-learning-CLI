## Approach

Kappa answers "how much better than chance do the two labellers agree?". It is the standard check before trusting hand labels and, later, a judge model's labels (problem p016). Rules of thumb: below 0.4 the labels are not reliable; above 0.8 they are very good.

## Code

```python
def cohens_kappa(a: list, b: list) -> float:
    """Agreement between two labellers beyond what chance would give. 1 = perfect, 0 = chance, <0 = worse than chance."""
    n = len(a)
    if n == 0 or n != len(b):
        raise ValueError("need two non-empty lists of equal length")
    labels = sorted(set(a) | set(b))
    observed = sum(x == y for x, y in zip(a, b)) / n
    expected = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)
```

## Cost

`O(n · labels)`.

## Another way

For more than two labellers use Fleiss' kappa or Krippendorff's alpha. When kappa is low, do not average the labels: fix the **instructions** (what counts as correct?) and relabel.
