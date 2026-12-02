import torch
from transformers import BertConfig, BertModel

from solution import masked_mean


def test_example():
    h = torch.tensor([[[1.0, 2.0], [3.0, 4.0], [100.0, 100.0]]])
    out = masked_mean(h, torch.tensor([[1, 1, 0]]))
    assert tuple(out.shape) == (1, 2), "the result is (B, C)."
    assert torch.allclose(out, torch.tensor([[2.0, 3.0]])), f"got {out.tolist()}: the padded position (100, 100) must not count."


def test_equals_unpadded_mean_and_ignores_padding_values():
    g = torch.Generator().manual_seed(0)
    h = torch.randn(3, 6, 4, generator=g)
    lengths = [6, 2, 4]
    mask = torch.tensor([[1] * L + [0] * (6 - L) for L in lengths])
    out = masked_mean(h, mask)
    for b, L in enumerate(lengths):
        assert torch.allclose(out[b], h[b, :L].mean(0), atol=1e-6), f"row {b} must equal the mean of its first {L} vectors only."
    h2 = h.clone()
    h2[mask == 0] = 1e3
    assert torch.allclose(masked_mean(h2, mask), out, atol=1e-5), "changing the padded vectors changed the result."


def test_bool_mask_and_empty_row():
    h = torch.ones(2, 3, 2)
    out = masked_mean(h, torch.tensor([[True, False, False], [False, False, False]]))
    assert not torch.isnan(out).any(), "an all-padding row gave nan: divide by max(count, 1)."
    assert torch.equal(out, torch.tensor([[1.0, 1.0], [0.0, 0.0]])), "bool masks must work; an empty row gives zeros."


def test_padding_does_not_change_a_sentence_vector_in_bert():
    torch.manual_seed(0)
    body = BertModel(BertConfig(vocab_size=20, hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
                                intermediate_size=64, max_position_embeddings=16)).eval()
    alone = torch.tensor([[2, 7, 8, 3]])
    batch = torch.tensor([[2, 7, 8, 3, 0, 0, 0], [2, 9, 10, 11, 12, 13, 3]])
    mask = torch.tensor([[1, 1, 1, 1, 0, 0, 0], [1] * 7])
    with torch.no_grad():
        a = masked_mean(body(input_ids=alone).last_hidden_state, torch.ones(1, 4, dtype=torch.long))
        b = masked_mean(body(input_ids=batch, attention_mask=mask).last_hidden_state, mask)
    assert torch.allclose(a[0], b[0], atol=1e-5), "the pooled vector of a sentence must not depend on the padding of its batch."
