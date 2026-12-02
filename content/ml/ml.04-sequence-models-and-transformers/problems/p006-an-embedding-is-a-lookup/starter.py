import torch
import torch.nn.functional as F


def embed(ids, table):
    """ids: integer tensor of any shape (...); table: (V, D). Returns (..., D): row ids[...] of the table."""
    return torch.zeros(ids.shape + (table.shape[1],), dtype=table.dtype)       # TODO


def embed_one_hot(ids, table):
    """The same result as a matrix product: one_hot(ids) (..., V) @ table (V, D)."""
    return torch.zeros(ids.shape + (table.shape[1],), dtype=table.dtype)       # TODO


def rows_with_gradient(ids, table):
    """Sorted list of the rows of `table` whose gradient is non-zero after embed(ids, table).sum().backward()."""
    return []                                                                    # TODO
