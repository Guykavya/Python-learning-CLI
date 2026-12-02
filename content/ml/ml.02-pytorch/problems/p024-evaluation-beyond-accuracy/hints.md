## Hint 1

Each example falls into exactly one of the `n · n` cells. Can you give every cell a single number (an index from `0` to `n·n - 1`) and
then count how often each index occurs, without a loop?

## Hint 2

Cell `(true, pred)` gets index `true * n + pred`. `torch.bincount(index, minlength=n * n)` counts them; reshape to `(n, n)`. For the
ratios, `torch.where(den > 0, num / den, 0)` avoids `nan` (divide by `den.clamp_min(1)` so the unused branch has no 0/0 either).

## Hint 3

```text
cm = bincount(y * n + pred, minlength = n * n).reshape(n, n)
recall    = where(row sums > 0,    diag / row sums,    0)
precision = where(column sums > 0, diag / column sums, 0)
```
