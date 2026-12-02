- **`k.T`** on a 3-D or 4-D tensor: it reverses every axis, so the shapes are wrong or, worse, silently mixed.
- **Masking after the softmax** (multiplying the weights by the mask): rows no longer sum to 1 and the masked keys already took
  probability mass (chapter trap 2).
- **Inverting the mask**: `masked_fill(mask, -inf)` forbids exactly the allowed positions.
- **Dividing by `√d_v`** or by the key count: `d` is the size of the query/key vectors.
- **Softmax over `dim=-2`**: columns sum to 1 instead of rows.
