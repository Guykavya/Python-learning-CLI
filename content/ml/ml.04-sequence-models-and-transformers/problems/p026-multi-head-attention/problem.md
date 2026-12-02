# Multi-head attention

Chapter section 6.8. Multi-head attention runs `h` attention heads in parallel, each in a subspace of size `d = C / h`, and
concatenates their outputs. The reshaping is where the bugs live.

Write in `solution.py`:

- `split_heads(x, n_heads)`: `(B, T, C)` → `(B, h, T, d)`. Head `j` gets the columns `j·d … (j+1)·d - 1` of `x`. (`view` to
  `(B, T, h, d)`, then move the head axis before time.)
- `merge_heads(x)`: the inverse, `(B, h, T, d)` → `(B, T, h·d)`, the heads concatenated along the last axis in head order. (`view`
  after `transpose` needs `.contiguous()`.)
- `class MultiHeadAttention(nn.Module)`, `MultiHeadAttention(C, n_heads, causal=True)`, with exactly two layers, `self.qkv =
  nn.Linear(C, 3 * C)` and `self.proj = nn.Linear(C, C)`:
  1. `q, k, v = self.qkv(x).split(C, dim=2)`, each `(B, T, C)`; split each into heads;
  2. scores `q k^T / √d` per head, `(B, h, T, T)`; if `causal`, forbid `j > i` with `-inf`; softmax over the keys;
  3. `weights @ v` → `(B, h, T, d)` → merge → `self.proj` → `(B, T, C)`.
  `forward(x, return_weights=False)` returns the output, or `(output, weights)` with `weights` `(B, h, T, T)` when asked.

The tests compare with single-head attention run on each head's slice of the weights, and with `nn.MultiheadAttention` holding the
same weights, in `float64`.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
torch.manual_seed(0)
mha = MultiHeadAttention(C=32, n_heads=4)
y, w = mha(torch.randn(2, 10, 32), return_weights=True)
y.shape, w.shape                                  # torch.Size([2, 10, 32]), torch.Size([2, 4, 10, 10])
sum(p.numel() for p in mha.parameters())          # 4224 = (32*96 + 96) + (32*32 + 32)
x = torch.arange(12.0).view(1, 2, 6)
split_heads(x, 3)[0, 1]                           # tensor([[2., 3.], [8., 9.]])   head 1 = columns 2..3
torch.equal(merge_heads(split_heads(x, 3)), x)    # True
```
