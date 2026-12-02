import torch
import torch.nn.functional as F

from solution import attention


def randn(*shape, seed):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed), dtype=torch.float64)


def test_tiny_case_by_hand():
    q = torch.tensor([[[1.0, 1.0], [2.0, 0.0]]], dtype=torch.float64)
    k = torch.tensor([[[1.0, 0.0], [1.0, 2.0]]], dtype=torch.float64)
    v = torch.tensor([[[10.0, 0.0], [0.0, 10.0]]], dtype=torch.float64)
    out = attention(q, k, v)
    assert torch.allclose(out[0, 1], torch.tensor([5.0, 5.0], dtype=torch.float64)), "query [2, 0] scores both keys 2: equal weights, output [5, 5]."
    assert abs(out[0, 0, 0].item() - 1.9557) < 1e-3, f"row 0 must be about [1.956, 8.044], got {out[0, 0].tolist()}: did you scale by 1/sqrt(d)?"


def test_equals_sdpa_for_one_head():
    q, k, v = randn(2, 5, 8, seed=0), randn(2, 5, 8, seed=1), randn(2, 5, 8, seed=2)
    got = attention(q, k, v)
    assert tuple(got.shape) == (2, 5, 8), f"(B, T, d) in, (B, T, d_v) out; got {tuple(got.shape)}."
    torch.testing.assert_close(got, F.scaled_dot_product_attention(q, k, v), atol=1e-10, rtol=0,
                               msg="differs from F.scaled_dot_product_attention: softmax(q k^T / sqrt(d)) v, softmax over the keys.")


def test_equals_sdpa_for_many_heads_and_different_sizes():
    q, k, v = randn(2, 3, 4, 6, seed=3), randn(2, 3, 7, 6, seed=4), randn(2, 3, 7, 5, seed=5)
    got = attention(q, k, v)
    assert tuple(got.shape) == (2, 3, 4, 5), f"(B, h, T_q, d) with (B, h, T_k, d_v) must give (B, h, T_q, d_v); got {tuple(got.shape)}."
    torch.testing.assert_close(got, F.scaled_dot_product_attention(q, k, v), atol=1e-10, rtol=0,
                               msg="4-D inputs: transpose only the last two axes of k (k.transpose(-2, -1), not k.T).")


def test_masks_match_sdpa():
    q, k, v = randn(2, 2, 6, 4, seed=6), randn(2, 2, 6, 4, seed=7), randn(2, 2, 6, 3, seed=8)
    causal = torch.tril(torch.ones(6, 6, dtype=torch.bool))
    torch.testing.assert_close(attention(q, k, v, causal), F.scaled_dot_product_attention(q, k, v, attn_mask=causal),
                               atol=1e-10, rtol=0, msg="causal mask: True = allowed; forbidden scores become -inf BEFORE the softmax.")
    keep = torch.tensor([[True, True, True, True, False, False], [True, True, True, True, True, True]])
    pad = keep[:, None, None, :]                                                  # (B, 1, 1, T_k): broadcast over heads and queries
    torch.testing.assert_close(attention(q, k, v, pad), F.scaled_dot_product_attention(q, k, v, attn_mask=pad),
                               atol=1e-10, rtol=0, msg="a padding mask of shape (B, 1, 1, T_k) must broadcast over heads and queries.")


def test_masked_keys_do_not_matter():
    q, k, v = randn(1, 4, 4, seed=9), randn(1, 4, 4, seed=10), randn(1, 4, 2, seed=11)
    mask = torch.tensor([True, True, False, False])
    v2 = v.clone(); v2[0, 2:] = 1e6
    k2 = k.clone(); k2[0, 2:] = -3.0
    torch.testing.assert_close(attention(q, k, v, mask), attention(q, k2, v2, mask), atol=1e-10, rtol=0,
                               msg="keys and values at masked positions must get weight exactly 0, whatever they hold.")
