## Approach

The report answers the questions that decide whether a judge may be used: does it agree with people **beyond chance** (kappa), how often does it fail to answer (abstentions are a failure of the judge, reported, not hidden), and **which way** does it err. For a regression gate the false pass is the dangerous error: a judge that accepts wrong answers lets regressions through.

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



def agreement_report(human, judge):
    if len(human) != len(judge):
        raise ValueError("human and judge must have the same length")
    n = len(human)
    used = [(h, j) for h, j in zip(human, judge) if j is not None]
    out = {"n": n, "n_used": len(used), "abstain_rate": (n - len(used)) / n if n else 0.0,
           "agreement": None, "kappa": None,
           "false_pass": sum(1 for h, j in used if j and not h), "false_fail": sum(1 for h, j in used if h and not j)}
    if used:
        out["agreement"] = sum(h == j for h, j in used) / len(used)
        out["kappa"] = cohens_kappa([h for h, _ in used], [j for _, j in used])
    return out
```

## Cost

`O(n)`.

## Another way

The chapter's rule: use a judge only if its agreement with humans on a labelled sample is high enough for the decision at stake, re-check when the judge model or the prompt changes, and keep a human-labelled "gold" slice in every evaluation.
