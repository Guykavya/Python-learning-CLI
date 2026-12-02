## Approach

Encode each `(true, pred)` pair as one integer `true · n + pred`, count with `bincount`, and reshape: row `i` holds the true class `i`.
Recall divides the diagonal by row sums (how many of class `i` were found); precision by column sums (how many predictions of `i` were
right). An empty row or column makes `0 / 0`; `torch.where` replaces it with 0, which is the usual reporting convention.

## Code

```python
import torch


def confusion(pred, y, n):
    return torch.bincount(y * n + pred, minlength=n * n).reshape(n, n)


def _safe_ratio(num, den):
    num, den = num.double(), den.double()
    return torch.where(den > 0, num / den.clamp_min(1), torch.zeros_like(num))


def recall(cm):
    return _safe_ratio(cm.diag(), cm.sum(1))


def precision(cm):
    return _safe_ratio(cm.diag(), cm.sum(0))
```

## Cost

O(N + n²): one pass over the examples, one over the matrix.

## Another way

`cm = torch.zeros(n, n, dtype=torch.long); cm.index_put_((y, pred), torch.ones_like(y), accumulate=True)`. Or
`torch.nan_to_num(diag / sums, nan=0.0)` after the division. In a report, show the per-class recall next to the class counts: a recall of
0 on a class with 2 examples is a different problem from 0 on a class with 200.
