## Hint 1

How long is the padded batch? For each sequence, how many pad ids do you append? For the mask: compare a row of positions
`0, 1, ..., T-1` with each sequence's length. Which comparison gives `True` exactly at the real tokens?

## Hint 2

A masked mean is "sum of the kept values divided by the number of kept values". Multiply `x` by the mask (as 0/1, with a trailing axis
of size 1 so it broadcasts over `D`), sum over time, and divide by the count of `True`s per row.

## Hint 3

```text
pad_batch:   T = max length; ids = [s + [pad_id] * (T - len(s))]; mask = arange(T)[None, :] < lengths[:, None]
masked_mean: m = mask[..., None] as x's dtype; return (x * m).sum(1) / m.sum(1)
make_embedding: nn.Embedding(V, D, padding_idx=pad_id)
```
