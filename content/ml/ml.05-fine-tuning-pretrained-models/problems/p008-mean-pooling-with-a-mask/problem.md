# Mean pooling with a mask

Chapter section 3.2. A frozen BERT body returns one vector per token, `last_hidden_state` of shape `(B, T, C)`. A linear probe needs
**one** vector per sentence. Mean pooling averages the vectors of the **real** tokens only: padded positions hold vectors too (the
model computes something there), and they must not count.

Write `masked_mean(hidden, mask)`:

- `hidden`: a float tensor `(B, T, C)`; `mask`: `(B, T)` of 0/1 (integer or bool);
- returns `(B, C)`: for each row, the sum of `hidden[b, t]` over positions with `mask[b, t] == 1`, divided by the number of such
  positions;
- a row whose mask is all zeros returns a vector of zeros (no `nan`: divide by at least 1);
- whatever the padded positions contain, the result does not change.

The tests also run it on a tiny BERT (built from a config) and check that a sentence's pooled vector is the same alone and inside a
padded batch. Use only torch and transformers (no scikit-learn, SciPy, pandas or `datasets`: with torch loaded they do not fit in the
runner's memory limit).

## Example

```python
h = torch.tensor([[[1., 2.], [3., 4.], [100., 100.]]])     # 1 sentence, 3 positions, the last one padding
masked_mean(h, torch.tensor([[1, 1, 0]]))                   # tensor([[2., 3.]])
```
