## Hint 1

Which two axes of `k` must be swapped so that `q @ k^T` gives `(..., T_q, T_k)`, whatever the leading axes are? (`k.T` reverses
**all** axes; you want only the last two.)

## Hint 2

`scores.masked_fill(~mask, float("-inf"))` puts `-inf` exactly where the mask is `False`; broadcasting takes care of a mask with fewer
axes. The softmax goes over the **last** axis, the keys.

## Hint 3

```text
scores = q @ k.transpose(-2, -1) / sqrt(q.shape[-1])
if mask is not None: scores = scores.masked_fill(~mask, -inf)
return softmax(scores, dim=-1) @ v
```
