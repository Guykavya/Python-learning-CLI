import math

import pytest

import torch
import torch.nn.functional as F
from torch import nn

from solution import generate


class CausalSelfAttention(nn.Module):
    def __init__(self, C, n_heads):
        super().__init__()
        self.h, self.d = n_heads, C // n_heads
        self.qkv, self.proj = nn.Linear(C, 3 * C), nn.Linear(C, C)

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = (t.view(B, T, self.h, self.d).transpose(1, 2) for t in self.qkv(x).split(C, dim=2))   # (B, h, T, d)
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.d)                                           # (B, h, T, T)
        allowed = torch.tril(torch.ones(T, T, dtype=torch.bool))                                       # key j <= query i
        w = F.softmax(scores.masked_fill(~allowed, float("-inf")), dim=-1)
        return self.proj((w @ v).transpose(1, 2).contiguous().view(B, T, C))


class Block(nn.Module):
    def __init__(self, C, n_heads):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(C), nn.LayerNorm(C)
        self.attn = CausalSelfAttention(C, n_heads)
        self.mlp = nn.Sequential(nn.Linear(C, 4 * C), nn.GELU(), nn.Linear(4 * C, C))

    def forward(self, x):
        x = x + self.attn(self.ln1(x))
        return x + self.mlp(self.ln2(x))


class GPT(nn.Module):
    def __init__(self, V, block_size=64, C=64, n_heads=4, n_layers=2):
        super().__init__()
        self.block_size = block_size
        self.tok, self.pos = nn.Embedding(V, C), nn.Embedding(block_size, C)
        self.blocks = nn.ModuleList([Block(C, n_heads) for _ in range(n_layers)])
        self.ln_f = nn.LayerNorm(C)
        self.head = nn.Linear(C, V, bias=False)
        self.head.weight = self.tok.weight                                  # weight tying
        self.apply(self._init)
        for n, p in self.named_parameters():
            if n.endswith("proj.weight") or n.endswith("mlp.2.weight"):
                nn.init.normal_(p, mean=0.0, std=0.02 / math.sqrt(2 * n_layers))

    @staticmethod
    def _init(m):
        if isinstance(m, nn.Linear):
            nn.init.normal_(m.weight, std=0.02)
            if m.bias is not None:
                nn.init.zeros_(m.bias)
        elif isinstance(m, nn.Embedding):
            nn.init.normal_(m.weight, std=0.02)

    def forward(self, idx):
        B, T = idx.shape
        if T > self.block_size:
            raise ValueError(f"sequence of {T} tokens exceeds block_size {self.block_size}")
        x = self.tok(idx) + self.pos(torch.arange(T))
        for blk in self.blocks:
            x = blk(x)
        return self.head(self.ln_f(x))                                      # (B, T, V)


def model(seed=0):
    torch.manual_seed(seed)
    return GPT(12, block_size=8, C=16, n_heads=2, n_layers=1)


def test_generates_three_block_sizes_of_tokens():
    m = model()
    out = generate(m, [1, 2, 3], 24, greedy=True)
    assert isinstance(out, list) and all(isinstance(i, int) for i in out), "return a list of Python ints."
    assert len(out) == 27 and out[:3] == [1, 2, 3], "return the prompt followed by n_new tokens."
    assert all(0 <= i < 12 for i in out), "every id must be in the vocabulary."


def test_each_greedy_token_equals_feeding_the_last_block_by_hand():
    for seed in range(3):
        m = model(seed)
        out = generate(m, [5, 4], 24, greedy=True)
        with torch.no_grad():
            for j in range(2, len(out)):
                ctx = torch.tensor([out[max(0, j - 8):j]])
                want = int(m(ctx)[0, -1].argmax())
                assert out[j] == want, (
                    f"seed {seed}, token {j}: expected {want}, the argmax of the model on the last 8 ids before it. "
                    "Crop the context with ids[-block_size:] and use the LAST position's logits.")


def test_a_prompt_longer_than_the_block_works():
    m = model(1)
    prompt = [i % 12 for i in range(15)]
    out = generate(m, prompt, 5, greedy=True)
    assert len(out) == 20, "a prompt longer than block_size must be cropped, not rejected."


def test_sampling_is_reproducible_and_top_k_1_is_greedy():
    m = model(2)
    a = generate(m, [1], 20, temperature=0.9, seed=4)
    b = generate(m, [1], 20, temperature=0.9, seed=4)
    assert a == b, "the same seed must give the same text: draw with torch.multinomial(..., generator=g)."
    assert generate(m, [1], 20, top_k=1, seed=7) == generate(m, [1], 20, greedy=True), "top_k=1 sampling is greedy decoding."
    with pytest.raises(ValueError):
        generate(m, [], 3)
