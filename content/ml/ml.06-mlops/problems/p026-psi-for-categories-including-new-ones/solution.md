## Approach

A categorical bin is a category, and the set of bins is not fixed: production can bring a value that training never saw (a new plan, a
typo, a new region), and training categories can vanish from a window. Looping over the union of both sets makes every such case a bin.
The `eps` floor then turns "0 in one of the samples" into a large but finite term, which is exactly the right signal: this category
was not there before (or is not there now).

## Code

```python
def psi_categorical(ref_shares, cur_values, eps=1e-4):
    if len(cur_values) == 0:
        raise ValueError("empty window: nothing to compare with the reference")
    cur = np.asarray(cur_values)
    cats = sorted(set(ref_shares) | set(cur.tolist()))
    p = np.array([ref_shares.get(c, 0.0) for c in cats]).clip(eps)
    q = np.array([np.mean(cur == c) for c in cats]).clip(eps)
    return float(np.sum((q - p) * np.log(q / p)))
```

## Complexity

`O(c * m)` for `c` categories and a window of `m` values (a `Counter` makes it `O(c + m)`).

## Another way

Count with `collections.Counter` and divide by the window length. Many teams also track the **share of unseen categories** as its own
metric (the chapter's monitoring checklist, item 3): it is easier to explain than a PSI value and it is often the first sign of an
upstream change. With a chi-square test the same union-of-categories idea applies.
