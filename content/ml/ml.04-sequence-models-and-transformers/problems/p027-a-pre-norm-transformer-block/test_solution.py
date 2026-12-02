import torch
from torch import nn

from solution import Block, param_breakdown


class GPT(nn.Module):
    """The chapter's GPT layout, built from your Block."""
    def __init__(self, V, block_size, C, n_heads, n_layers):
        super().__init__()
        self.tok, self.pos = nn.Embedding(V, C), nn.Embedding(block_size, C)
        self.blocks = nn.ModuleList([Block(C, n_heads) for _ in range(n_layers)])
        self.ln_f = nn.LayerNorm(C)
        self.head = nn.Linear(C, V, bias=False)
        self.head.weight = self.tok.weight


def n(m):
    return sum(p.numel() for p in m.parameters())


def test_block_keeps_the_shape():
    torch.manual_seed(0)
    blk = Block(32, 4)
    assert tuple(blk(torch.randn(2, 10, 32)).shape) == (2, 10, 32), "a block maps (B, T, C) to (B, T, C)."
    assert n(blk) == 12 * 32 * 32 + 13 * 32, f"Block(32, 4) must have 12704 parameters, got {n(blk)}: check the MLP sizes (C -> 4C -> C)."


def test_block_is_pre_norm_with_residuals():
    torch.manual_seed(1)
    blk = Block(16, 2).double()
    with torch.no_grad():
        for p in blk.parameters():
            p.add_(0.1 * torch.randn_like(p))                     # move the layer norms away from scale 1, shift 0
        x = torch.randn(3, 5, 16, dtype=torch.float64)
        h = x + blk.attn(blk.ln1(x))
        want = h + blk.mlp(blk.ln2(h))
        got = blk(x)
    torch.testing.assert_close(got, want, atol=1e-12, rtol=0, msg=(
        "the block must compute x = x + attn(ln1(x)) and then x + mlp(ln2(x)): norm BEFORE each sub-layer, the original x added back."))


def test_zero_sub_layers_give_the_identity():
    torch.manual_seed(2)
    blk = Block(16, 2)
    with torch.no_grad():
        for lin in (blk.attn.proj, blk.mlp[2]):
            lin.weight.zero_(); lin.bias.zero_()
        x = torch.randn(2, 4, 16)
        assert torch.allclose(blk(x), x, atol=1e-6), (
            "with both sub-layers outputting zero the block must return x unchanged: add the UN-normalised x back.")


def test_breakdown_matches_the_chapter_and_real_models():
    assert param_breakdown(98, 64, 64, 2) == {"embeddings": 10368, "attention": 33280, "mlp": 66176, "layer norms": 640,
                                              "total": 110464}, "the chapter's GPT (V=98, block 64, C=64, 2 layers) has these counts (7.3)."
    for V, T, C, h, L in [(50, 16, 32, 2, 2), (11, 8, 24, 3, 3), (200, 128, 48, 4, 1)]:
        torch.manual_seed(0)
        m = GPT(V, T, C, h, L)
        real = {"embeddings": n(m.tok) + n(m.pos), "attention": sum(n(b.attn) for b in m.blocks),
                "mlp": sum(n(b.mlp) for b in m.blocks), "layer norms": sum(n(b.ln1) + n(b.ln2) for b in m.blocks) + n(m.ln_f),
                "total": n(m)}
        got = param_breakdown(V, T, C, L)
        assert got == real, f"V={V}, block_size={T}, C={C}, L={L}: formula {got} but the real model has {real}."
