# An embedding is a lookup

Chapter section 2.1. A token id is only a label. An **embedding** replaces id `i` by row `i` of a learned table `W` of shape `(V, D)`.
That is exactly the product of a one-hot vector with `W`, only without building the vector of zeros. Because only the looked-up rows
take part in the computation, only those rows receive a gradient.

Write three functions in `solution.py`:

- `embed(ids, table)`: `ids` is an integer tensor of **any shape** `(...)`, `table` is `(V, D)`. Return the rows, shape `(..., D)`.
  Do not use `nn.Embedding` here: indexing does it in one expression.
- `embed_one_hot(ids, table)`: the same result computed as `one_hot(ids) @ table` (`F.one_hot` gives integers; convert them to the
  table's dtype before the product).
- `rows_with_gradient(ids, table)`: the **sorted list** of row indices whose gradient is non-zero after
  `embed(ids, table).sum().backward()`. Work on a detached copy of `table` that requires a gradient, so the caller's tensor is untouched.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
table = torch.arange(12.0).reshape(6, 2)       # V = 6, D = 2: row i is [2i, 2i + 1]
ids = torch.tensor([[2, 5, 2], [0, 1, 3]])     # (B, T) = (2, 3)
embed(ids, table).shape                        # torch.Size([2, 3, 2])
embed(ids, table)[0, 1]                        # tensor([10., 11.])
torch.equal(embed_one_hot(ids, table), embed(ids, table))   # True
rows_with_gradient(ids, table)                 # [0, 1, 2, 3, 5]   (row 4 is never used)
```
