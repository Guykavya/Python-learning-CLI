## Approach

Batch the inputs (two calls, not `2n`), then compare element by element. The functions only need a callable, so the same suite runs
against any model: TF-IDF, a fine-tuned transformer, or a fake one in a test.

## Code

```python
def invariance_failures(predict, pairs):
    a = list(predict([t for t, _ in pairs]))
    b = list(predict([c for _, c in pairs]))
    return [i for i, (x, z) in enumerate(zip(a, b)) if x != z]


def directional_failures(score, pairs, expected):
    if len(expected) != len(pairs) or any(e not in ("up", "down") for e in expected):
        raise ValueError("expected must hold 'up' or 'down' for every pair")
    old = list(score([t for t, _ in pairs]))
    new = list(score([c for _, c in pairs]))
    return [i for i, (o, n, e) in enumerate(zip(old, new, expected))
            if (e == "up" and not n > o) or (e == "down" and not n < o)]
```

## Complexity

Two model calls and `O(n)` comparisons.

## Another way

A tolerance makes directional tests less brittle (`new < old - 0.01`), and the CheckList library generates cases from templates
(`"the acting in {name} was {adj}"`). Keep the suite in version control and run it on every new model, like unit tests.
