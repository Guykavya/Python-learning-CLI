# Batches with dynamic padding

Chapter sections 3.1 and 9.2. Padding every review to the longest review of the whole dataset wastes computation: most batches
would be mostly padding. **Dynamic padding** pads each batch only to **its own** longest member.

Write `make_batch(ids, labels, idx, pad_id)`:

- `ids` is a list of token-id lists (different lengths), `labels` a list (or NumPy array) of ints or `None`, `idx` the positions of
  the examples in this batch (a list, `range` or NumPy array), in the order to use;
- return `(x, m, y)`: `x` a `torch.long` tensor `(len(idx), L)` where `L` is the longest selected sequence, filled with `pad_id` on
  the right; `m` the attention mask (`torch.long`, 1 on real tokens, 0 on padding); `y` a `torch.long` tensor of the selected labels,
  or `None` when `labels` is `None`;
- do not change `ids`.

Use only torch and NumPy (no scikit-learn, SciPy, pandas or `datasets`).

## Example

```python
ids = [[2, 5, 3], [2, 5, 6, 7, 3], [2, 9, 3]]
x, m, y = make_batch(ids, [0, 1, 1], [2, 0], pad_id=0)
x        # tensor([[2, 9, 3], [2, 5, 3]])          length 3: the long example is not in this batch
y        # tensor([1, 0])
```
