import torch

from solution import causal_mask, causal_self_attention


def setup(seed=0, B=2, T=6, C=8, d=4):
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(B, T, C, generator=g, dtype=torch.float64)
    W = [torch.randn(C, d, generator=g, dtype=torch.float64) for _ in range(3)]
    return x, W


def test_mask_is_the_lower_triangle():
    m = causal_mask(3)
    assert m.dtype == torch.bool, "the mask must be torch.bool (masked_fill needs booleans)."
    assert m.tolist() == [[True, False, False], [True, True, False], [True, True, True]], (
        f"got {m.tolist()}: True where key j <= query i (lower triangle WITH the diagonal).")


def test_future_weights_are_zero_and_rows_sum_to_one():
    x, W = setup()
    out, w = causal_self_attention(x, *W)
    assert tuple(out.shape) == (2, 6, 4) and tuple(w.shape) == (2, 6, 6), "out is (B, T, d), weights (B, T, T)."
    upper = torch.triu(torch.ones(6, 6, dtype=torch.bool), diagonal=1)
    assert (w[:, upper] == 0).all(), "every weight above the diagonal (a later key) must be exactly 0."
    torch.testing.assert_close(w.sum(-1), torch.ones(2, 6, dtype=torch.float64), msg="each row of weights must sum to 1.")
    assert (w[:, 0, 0] == 1).all(), "position 0 can only look at itself: weight 1."


def test_changing_a_later_token_does_not_change_earlier_outputs():
    x, W = setup(seed=1)
    out, _ = causal_self_attention(x, *W)
    for t in range(5):
        x2 = x.clone()
        x2[:, t + 1:] = torch.randn(x2[:, t + 1:].shape, generator=torch.Generator().manual_seed(10 + t), dtype=torch.float64)
        out2, _ = causal_self_attention(x2, *W)
        assert torch.allclose(out[:, :t + 1], out2[:, :t + 1], atol=1e-12), (
            f"changing tokens after position {t} changed the outputs at positions <= {t}: the model reads the future.")
        assert not torch.allclose(out[:, t + 1:], out2[:, t + 1:]), "outputs from the changed position on should change."
