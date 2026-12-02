import torch

from solution import make_embedding, masked_mean, pad_batch


def test_pad_batch_pads_on_the_right_and_builds_the_mask():
    ids, mask = pad_batch([[3, 4, 5], [2, 1], [4]])
    assert ids.dtype == torch.long and mask.dtype == torch.bool, "ids must be torch.long and mask torch.bool."
    assert ids.tolist() == [[3, 4, 5], [2, 1, 0], [4, 0, 0]], f"got {ids.tolist()}: pad each sequence on the RIGHT with pad_id."
    assert mask.tolist() == [[True, True, True], [True, True, False], [True, False, False]], (
        f"got {mask.tolist()}: the mask is True exactly at the real tokens.")
    ids9, mask9 = pad_batch([[1], [2, 3]], pad_id=9)
    assert ids9.tolist() == [[1, 9], [2, 3]] and mask9.tolist() == [[True, False], [True, True]], "use the given pad_id, not 0."


def test_masked_mean_ignores_the_padding():
    x = torch.tensor([[[1.0], [2.0], [3.0]], [[4.0], [6.0], [100.0]]])
    got = masked_mean(x, torch.tensor([[True, True, True], [True, True, False]]))
    assert got.tolist() == [[2.0], [5.0]], f"got {got.tolist()}: the second mean is (4 + 6) / 2; the 100 is padding and must not count."


def test_masked_mean_equals_the_mean_of_each_unpadded_sequence():
    g = torch.Generator().manual_seed(0)
    seqs = [[1, 2, 3, 4, 5], [6, 7], [8], [9, 1, 2]]
    ids, mask = pad_batch(seqs)
    table = torch.randn(10, 6, generator=g, dtype=torch.float64)
    x = table[ids]
    x = torch.where(mask[..., None], x, torch.full_like(x, 1e6))          # garbage at every pad position
    got = masked_mean(x, mask)
    assert got.shape == (4, 6) and got.dtype == torch.float64, "masked_mean returns (B, D) in x's dtype."
    for b, s in enumerate(seqs):
        torch.testing.assert_close(got[b], table[torch.tensor(s)].mean(0), msg=(
            f"sequence {b}: masked_mean must equal the plain mean of the {len(s)} real vectors, whatever the pad positions hold."))


def test_pad_row_is_zero_and_gets_no_gradient():
    torch.manual_seed(0)
    emb = make_embedding(7, 4, pad_id=0)
    assert emb.weight[0].abs().sum().item() == 0.0, "the pad row must start as zeros: pass padding_idx to nn.Embedding."
    ids, _ = pad_batch([[3, 4, 5], [2], [6, 1]])
    emb(ids).pow(2).sum().backward()
    assert emb.weight.grad[0].abs().sum().item() == 0.0, "the pad row must receive no gradient (padding_idx does this)."
    assert emb.weight.grad[3].abs().sum().item() > 0.0, "real rows must still learn."
    emb5 = make_embedding(7, 4, pad_id=5)
    assert emb5.padding_idx == 5, "use the given pad_id as padding_idx."
