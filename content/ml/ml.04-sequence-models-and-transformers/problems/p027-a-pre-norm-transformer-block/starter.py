import math

import torch
import torch.nn.functional as F
from torch import nn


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
    """Pre-norm transformer block: x = x + attn(ln1(x)); x = x + mlp(ln2(x))."""
    def __init__(self, C, n_heads):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(C), nn.LayerNorm(C)
        self.attn = CausalSelfAttention(C, n_heads)
        self.mlp = nn.Sequential(nn.Linear(C, 4 * C), nn.GELU(), nn.Linear(4 * C, C))

    def forward(self, x):
        return x                                                        # TODO: the two pre-norm residual steps


def param_breakdown(V, block_size, C, L):
    """Parameter counts of the chapter's GPT (tied head, biases everywhere except the head), by formula."""
    return {"embeddings": 0, "attention": 0, "mlp": 0, "layer norms": 0, "total": 0}     # TODO
