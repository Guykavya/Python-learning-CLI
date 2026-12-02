import math

import torch
import torch.nn.functional as F
from torch import nn

from solution import MultiHeadAttention, merge_heads, split_heads


def test_split_and_merge_heads():
    x = torch.arange(12.0).view(1, 2, 6)
    s = split_heads(x, 3)
    assert tuple(s.shape) == (1, 3, 2, 2), f"(B, T, C) = (1, 2, 6) with 3 heads must give (B, h, T, d) = (1, 3, 2, 2), got {tuple(s.shape)}."
    assert s[0, 1].tolist() == [[2.0, 3.0], [8.0, 9.0]], (
        f"head 1 must hold columns 2..3 of every time step, got {s[0, 1].tolist()}: view(B, T, h, d) THEN transpose(1, 2).")
    assert torch.equal(merge_heads(s), x), "merge_heads(split_heads(x)) must give x back."
    y = torch.randn(2, 4, 5, 3)
    assert torch.equal(split_heads(merge_heads(y), 4), y), "split_heads(merge_heads(y)) must give y back."


def single_head(x, Wq, bq, Wk, bk, Wv, bv, causal):
    q, k, v = x @ Wq.T + bq, x @ Wk.T + bk, x @ Wv.T + bv
    s = q @ k.transpose(-2, -1) / math.sqrt(q.shape[-1])
    if causal:
        T = x.shape[1]
        s = s.masked_fill(~torch.tril(torch.ones(T, T, dtype=torch.bool)), float("-inf"))
    return F.softmax(s, -1) @ v


def test_equals_single_head_attention_per_head_then_concat():
    torch.manual_seed(0)
    C, h = 12, 3
    d = C // h
    for causal in (True, False):
        mha = MultiHeadAttention(C, h, causal=causal).double()
        x = torch.randn(2, 5, C, dtype=torch.float64)
        W, b = mha.qkv.weight, mha.qkv.bias
        heads = []
        for j in range(h):
            rows = [slice(part * C + j * d, part * C + (j + 1) * d) for part in range(3)]
            heads.append(single_head(x, W[rows[0]], b[rows[0]], W[rows[1]], b[rows[1]], W[rows[2]], b[rows[2]], causal))
        want = mha.proj(torch.cat(heads, dim=-1))
        with torch.no_grad():
            got = mha(x)
        assert tuple(got.shape) == (2, 5, C), f"the output must be (B, T, C), got {tuple(got.shape)}."
        torch.testing.assert_close(got, want, atol=1e-10, rtol=0, msg=(
            f"causal={causal}: head j must be ordinary attention on columns j*d..(j+1)*d-1 of q, k and v, scaled by sqrt(d), "
            "and the heads concatenated in order before proj."))


def test_matches_nn_multiheadattention():
    torch.manual_seed(1)
    mha = MultiHeadAttention(32, 4).double()
    ref = nn.MultiheadAttention(32, 4, batch_first=True).double()
    with torch.no_grad():
        ref.in_proj_weight.copy_(mha.qkv.weight); ref.in_proj_bias.copy_(mha.qkv.bias)
        ref.out_proj.weight.copy_(mha.proj.weight); ref.out_proj.bias.copy_(mha.proj.bias)
        x = torch.randn(2, 10, 32, dtype=torch.float64)
        y, w = mha(x, return_weights=True)
        forbidden = torch.triu(torch.ones(10, 10, dtype=torch.bool), diagonal=1)
        ry, rw = ref(x, x, x, attn_mask=forbidden, average_attn_weights=False)
    assert tuple(w.shape) == (2, 4, 10, 10), f"return_weights=True must also give the weights (B, h, T, T), got {tuple(w.shape)}."
    torch.testing.assert_close(y, ry, atol=1e-10, rtol=0, msg="output differs from nn.MultiheadAttention with the same weights.")
    torch.testing.assert_close(w, rw, atol=1e-10, rtol=0, msg="per-head weights differ from nn.MultiheadAttention's.")


def test_parameter_count():
    assert sum(p.numel() for p in MultiHeadAttention(32, 4).parameters()) == 4224, "only qkv = Linear(C, 3C) and proj = Linear(C, C)."
