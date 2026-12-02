# The causal mask

Chapter section 6.5. A language model predicts token `t + 1` from tokens `0 … t`. In training it sees the whole sequence at once, so
attention must be stopped from looking at later positions: position `t` may attend only to positions `≤ t`. Otherwise it reads the
answer off its input.

Write in `solution.py`:

- `causal_mask(T)`: a `(T, T)` `torch.bool` tensor, `True` at `[i, j]` when `j <= i` (the lower triangle with the diagonal).
- `causal_self_attention(x, Wq, Wk, Wv)`: `x` is `(B, T, C)`, the three matrices are `(C, d)`. Compute `q = x @ Wq`, `k = x @ Wk`,
  `v = x @ Wv`, the scores `q k^T / √d`, set the forbidden scores to `-inf` with `causal_mask`, softmax over the keys. Return
  `(out, weights)`: `out` `(B, T, d)` and `weights` `(B, T, T)`.

The tests check the property that matters, the way the chapter does: **change a future token and the earlier outputs must not move.**

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
causal_mask(3)
# tensor([[ True, False, False],
#         [ True,  True, False],
#         [ True,  True,  True]])
torch.manual_seed(0)
x, Wq, Wk, Wv = torch.randn(1, 4, 6), torch.randn(6, 3), torch.randn(6, 3), torch.randn(6, 3)
out, w = causal_self_attention(x, Wq, Wk, Wv)
w[0, 0]           # tensor([1., 0., 0., 0.])     the first position can only look at itself
w[0].sum(-1)      # tensor([1.0000, 1.0000, 1.0000, 1.0000])
```
