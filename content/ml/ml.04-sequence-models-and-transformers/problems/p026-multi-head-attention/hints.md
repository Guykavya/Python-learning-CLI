## Hint 1

Take `x` of shape `(1, 2, 6)` and `h = 3`. After `view(1, 2, 3, 2)`, what is `[0, t, j]`? Which `transpose` makes the shape
`(1, 3, 2, 2)` so that `[0, j]` is head `j` for all time steps?

## Hint 2

Matrix multiplication batches over `(B, h)`, so the attention code is the same as for one head once the shapes are `(B, h, T, d)`. After
`transpose(1, 2)` the memory is not in row order any more, and `view` refuses (`.contiguous()` first, or use `reshape`).

## Hint 3

```text
split_heads: x.view(B, T, h, C // h).transpose(1, 2)
merge_heads: x.transpose(1, 2).contiguous().view(B, T, h * d)
forward: q, k, v = qkv(x).split(C, 2) -> split_heads each
         scores = q @ k^T / sqrt(d); causal mask; w = softmax; y = proj(merge_heads(w @ v))
```
