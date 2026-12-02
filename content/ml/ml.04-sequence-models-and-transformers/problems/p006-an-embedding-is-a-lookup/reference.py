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
