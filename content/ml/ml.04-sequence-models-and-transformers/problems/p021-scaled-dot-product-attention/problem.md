# Scaled dot-product attention

Chapter sections 6.3 and 6.5. Write `attention(q, k, v, mask=None)` in `solution.py`:

```
attention(q, k, v) = softmax(q k^T / √d) v
```

- `q` is `(..., T_q, d)`, `k` is `(..., T_k, d)`, `v` is `(..., T_k, d_v)`; the leading axes `...` are any batch axes, for example
  `(B,)` for one head or `(B, h)` for several heads. `d` is the last axis of `q`.
- `mask` is `None` or a `torch.bool` tensor broadcastable to `(..., T_q, T_k)`, **`True` where attending is allowed** (the same
  convention as `F.scaled_dot_product_attention`'s boolean `attn_mask`). Set the forbidden scores to `-inf` **before** the softmax.
- Return `(..., T_q, d_v)`.

Do not call `F.scaled_dot_product_attention` yourself: the test uses it as the referee, in `float64`, with `atol=1e-10`. Every row of
the mask the test uses keeps at least one key (a row with every key masked gives `nan`, chapter 6.5).

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
q = torch.tensor([[[1.0, 1.0], [2.0, 0.0]]])        # (B, T, d) = (1, 2, 2)
k = torch.tensor([[[1.0, 0.0], [1.0, 2.0]]])
v = torch.tensor([[[10.0, 0.0], [0.0, 10.0]]])
attention(q, k, v)                                   # tensor([[[1.9557, 8.0443], [5.0000, 5.0000]]])
causal = torch.tril(torch.ones(2, 2, dtype=torch.bool))
attention(q, k, v, causal)                           # tensor([[[10., 0.], [ 5., 5.]]])
```
