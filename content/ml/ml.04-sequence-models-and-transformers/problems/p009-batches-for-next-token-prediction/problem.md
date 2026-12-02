# Batches for next-token prediction

Chapter section 3.1. A language model needs no labels beyond the text itself: the target at every position is the **next** token, so
the targets are the inputs shifted by one.

```
text:    h  e  l  l  o
input x: h  e  l  l        position t sees x_t
target y:   e  l  l  o        and must predict y_t = x_(t+1)
```

Write the chapter's `get_batch(data, B, T, gen)` in `solution.py`. `data` is a 1-D `torch.long` tensor of token ids, `gen` a
`torch.Generator`.

1. Draw the `B` start positions with exactly `ix = torch.randint(0, len(data) - T - 1, (B,), generator=gen)` (so the same generator
   state always gives the same batch, and the tests can reproduce it).
2. `x[b] = data[i : i + T]` and `y[b] = data[i + 1 : i + T + 1]` for the start `i = ix[b]`.
3. Return `x, y`, both of shape `(B, T)` and dtype `torch.long`.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
data = torch.arange(100, 120)
x, y = get_batch(data, 2, 5, torch.Generator().manual_seed(0))
x    # tensor([[104, 105, 106, 107, 108], [103, 104, 105, 106, 107]])
y    # tensor([[105, 106, 107, 108, 109], [104, 105, 106, 107, 108]])
```
