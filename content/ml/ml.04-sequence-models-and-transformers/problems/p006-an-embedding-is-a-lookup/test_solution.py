import torch
from torch import nn

from solution import embed, embed_one_hot, rows_with_gradient


def test_lookup_returns_rows_and_keeps_the_index_shape():
    table = torch.arange(12.0).reshape(6, 2)
    ids = torch.tensor([[2, 5, 2], [0, 1, 3]])
    out = embed(ids, table)
    assert tuple(out.shape) == (2, 3, 2), f"ids (B, T) = (2, 3) must give (B, T, D) = (2, 3, 2), got {tuple(out.shape)}."
    assert out[0, 1].tolist() == [10.0, 11.0], "embed(ids)[0, 1] must be row 5 of the table."
    assert torch.equal(out[0, 0], out[0, 2]), "the same id must give the same vector wherever it appears."
    ids3 = torch.randint(0, 6, (4, 3, 5), generator=torch.Generator().manual_seed(0))
    assert tuple(embed(ids3, table).shape) == (4, 3, 5, 2), "ids of any shape (...) must give (..., D)."


def test_equals_nn_embedding_with_the_same_weight():
    g = torch.Generator().manual_seed(1)
    table = torch.randn(10, 4, generator=g, dtype=torch.float64)
    emb = nn.Embedding(10, 4, _weight=table.clone()).double()
    ids = torch.randint(0, 10, (3, 7), generator=g)
    torch.testing.assert_close(embed(ids, table), emb(ids), msg="embed must equal nn.Embedding with the same weight table.")


def test_one_hot_product_equals_the_lookup():
    g = torch.Generator().manual_seed(2)
    table = torch.randn(9, 5, generator=g, dtype=torch.float64)
    ids = torch.randint(0, 9, (2, 6), generator=g)
    got = embed_one_hot(ids, table)
    assert got.dtype == torch.float64, "convert the one-hot matrix to the table's dtype before multiplying."
    torch.testing.assert_close(got, table[ids], atol=1e-12, rtol=0, msg="one_hot(ids) @ table must equal the row lookup.")
    ids_last = torch.tensor([[0, 1]])
    assert tuple(embed_one_hot(ids_last, table).shape) == (1, 2, 5), (
        "use one_hot(ids, V) with V = table.shape[0]: without it, ids that never reach V - 1 give too few columns.")


def test_only_used_rows_receive_a_gradient():
    table = torch.arange(12.0).reshape(6, 2)
    ids = torch.tensor([[2, 5, 2], [0, 1, 3]])
    assert rows_with_gradient(ids, table) == [0, 1, 2, 3, 5], "rows 0, 1, 2, 3, 5 are looked up; row 4 never is, so it gets no gradient."
    assert table.grad is None and not table.requires_grad, "do not change the caller's table: work on a detached clone."
    assert rows_with_gradient(torch.tensor([4, 4]), table) == [4], "only row 4 is used here."
