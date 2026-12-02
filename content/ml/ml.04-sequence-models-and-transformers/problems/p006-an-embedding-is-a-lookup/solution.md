## Approach

Advanced indexing with an integer tensor picks rows and keeps the shape of the index tensor, adding the row's `D` values as a new last
axis. The one-hot product computes the same numbers the slow way: a row of zeros with a single 1 picks one row of the table. In the
backward pass, indexing scatters the incoming gradient back into the used rows only, which is why big vocabularies have mostly-zero
gradients for their embedding tables.

## Code

```python

import torch
import torch.nn.functional as F


def embed(ids, table):
    """ids: integer tensor of any shape (...); table: (V, D). Returns (..., D): row ids[...] of the table."""
    return table[ids]


def embed_one_hot(ids, table):
    """The same result as a matrix product: one_hot(ids) (..., V) @ table (V, D)."""
    return F.one_hot(ids, table.shape[0]).to(table.dtype) @ table


def rows_with_gradient(ids, table):
    """Sorted list of the rows of `table` whose gradient is non-zero after embed(ids, table).sum().backward()."""
    w = table.detach().clone().requires_grad_(True)
    embed(ids, w).sum().backward()
    return [i for i in range(w.shape[0]) if bool(w.grad[i].abs().sum() > 0)]
```

## Complexity

`embed`: O(N · D) for N ids (a copy of N rows). `embed_one_hot`: O(N · V · D), plus an `(N, V)` matrix of zeros in memory, which for
`V = 50,000` is why nobody does it this way.

## Another way

`F.embedding(ids, table)` is the functional form of `nn.Embedding` and does the same lookup. `nn.Embedding(V, D, sparse=True)` returns
a sparse gradient that stores only the used rows; some optimisers (`SparseAdam`) use it to skip the untouched rows entirely.
