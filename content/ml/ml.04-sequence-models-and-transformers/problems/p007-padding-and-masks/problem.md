# Padding and masks

Chapter section 2.2. Sequences in a batch must have the same length, so the short ones are **padded** with a special id. Two things must
then hold: the padding must not leak into any average or loss, and the pad embedding should not learn anything.

Write three functions in `solution.py`:

- `pad_batch(seqs, pad_id=0)`: `seqs` is a list of lists of ids, each with at least one id. Pad every sequence on the **right** to the
  longest length `T`. Return `(ids, mask)`: `ids` a `torch.long` tensor `(B, T)`, `mask` a `torch.bool` tensor `(B, T)` that is `True`
  at real tokens and `False` at padding.
- `masked_mean(x, mask)`: `x` is `(B, T, D)`, `mask` is `(B, T)`. Return the mean over the **real** positions of each sequence,
  shape `(B, D)`, in the dtype of `x`. It must equal the plain mean of the unpadded sequence, whatever values sit at the pad positions.
- `make_embedding(V, D, pad_id=0)`: an `nn.Embedding` whose row `pad_id` is all zeros and receives no gradient (look at the
  `padding_idx` argument).

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
ids, mask = pad_batch([[3, 4, 5], [2, 1], [4]])
ids        # tensor([[3, 4, 5], [2, 1, 0], [4, 0, 0]])
mask       # tensor([[ True,  True,  True], [ True,  True, False], [ True, False, False]])

x = torch.tensor([[[1.0], [2.0], [3.0]], [[4.0], [6.0], [100.0]]])        # (2, 3, 1); 100 sits at a pad position
masked_mean(x, torch.tensor([[True, True, True], [True, True, False]]))   # tensor([[2.], [5.]])
x.mean(1)                                                                  # tensor([[ 2.0000], [36.6667]])  <- polluted by the pad
```
