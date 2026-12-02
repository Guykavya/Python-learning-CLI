import math

import torch
import torch.nn.functional as F
from torch import nn


class CausalSelfAttention(nn.Module):
    def __init__(self, C, n_heads):
        super().__init__()
        self.h, self.d = n_heads, C // n_heads
        self.qkv, self.proj = nn.Linear(C, 3 * C), nn.Linear(C, C)

    def forward(self, x, cache=None):
        B, T, C = x.shape
        q, k, v = (t.view(B, T, self.h, self.d).transpose(1, 2) for t in self.qkv(x).split(C, dim=2))      # (B, h, T, d)
        if cache is not None:                                           # generation: x holds only the NEW tokens
            if cache["k"] is not None:
                k, v = torch.cat([cache["k"], k], dim=2), torch.cat([cache["v"], v], dim=2)
            cache["k"], cache["v"] = k, v
        S = k.shape[2]                                                  # number of keys = past + new
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.d)            # (B, h, T, S)
        allowed = torch.arange(S)[None, :] <= (torch.arange(T)[:, None] + S - T)   # query i sits at absolute position S-T+i
        w = F.softmax(scores.masked_fill(~allowed, float("-inf")), dim=-1)
        return self.proj((w @ v).transpose(1, 2).contiguous().view(B, T, C))


class Block(nn.Module):
    def __init__(self, C, n_heads):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(C), nn.LayerNorm(C)
        self.attn = CausalSelfAttention(C, n_heads)
        self.mlp = nn.Sequential(nn.Linear(C, 4 * C), nn.GELU(), nn.Linear(4 * C, C))

    def forward(self, x, cache=None):
        x = x + self.attn(self.ln1(x), cache)
        return x + self.mlp(self.ln2(x))


class GPT(nn.Module):
    def __init__(self, V, block_size=64, C=64, n_heads=4, n_layers=2):
        super().__init__()
        self.block_size = block_size
        self.tok, self.pos = nn.Embedding(V, C), nn.Embedding(block_size, C)
        self.blocks = nn.ModuleList([Block(C, n_heads) for _ in range(n_layers)])
        self.ln_f = nn.LayerNorm(C)
        self.head = nn.Linear(C, V, bias=False)
        self.head.weight = self.tok.weight                              # weight tying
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

    def new_caches(self):
        return [{"k": None, "v": None} for _ in self.blocks]

    def forward(self, idx, caches=None):
        B, T = idx.shape
        start = 0 if caches is None or caches[0]["k"] is None else caches[0]["k"].shape[2]
        if start + T > self.block_size:
            raise ValueError(f"sequence of {start + T} tokens exceeds block_size {self.block_size}")
        x = self.tok(idx) + self.pos(torch.arange(start, start + T))     # positions continue after the cached ones
        for i, blk in enumerate(self.blocks):
            x = blk(x, None if caches is None else caches[i])
        return self.head(self.ln_f(x))                                  # (B, T, V)


def next_token_probs(logits, temperature=1.0, top_k=None, top_p=None):
    """The chapter's filter (section 8.2). logits: (B, V)."""
    logits = logits / temperature
    if top_k is not None:
        kth = logits.topk(min(top_k, logits.shape[-1])).values[:, -1, None]
        logits = logits.masked_fill(logits < kth, float("-inf"))
    if top_p is not None:
        sl, si = logits.sort(descending=True)
        p = F.softmax(sl, -1)
        drop = (p.cumsum(-1) - p) > top_p
        logits = torch.full_like(logits, float("-inf")).scatter(-1, si, sl.masked_fill(drop, float("-inf")))
    return F.softmax(logits, -1)


@torch.no_grad()
def sample(model, prompt_ids, n_new, temperature=1.0, top_k=None, top_p=None, seed=0):
    """The chapter's sampler WITHOUT a cache: every step re-runs the model on the whole (cropped) context."""
    model.eval()
    g = torch.Generator().manual_seed(seed)
    ids = torch.tensor([prompt_ids])
    for _ in range(n_new):
        logits = model(ids[:, -model.block_size:])[:, -1]
        if temperature == 0:
            nxt = logits.argmax(-1, keepdim=True)
        else:
            nxt = torch.multinomial(next_token_probs(logits, temperature, top_k, top_p), 1, generator=g)
        ids = torch.cat([ids, nxt], dim=1)
    return ids[0].tolist()


@torch.no_grad()
def sample_cached(model, prompt_ids, n_new, temperature=1.0, top_k=None, top_p=None, seed=0):
    """Same tokens as sample(), but each step feeds only the new token and reuses the cached keys and values."""
    if len(prompt_ids) + n_new > model.block_size:
        raise ValueError("the cached version cannot slide the window: prompt + new tokens must fit in block_size")
    model.eval()
    g = torch.Generator().manual_seed(seed)
    caches = model.new_caches()
    ids = list(prompt_ids)
    logits = model(torch.tensor([ids]), caches)[:, -1]                  # the prompt is processed ONCE, filling the caches
    for _ in range(n_new):
        if temperature == 0:
            nxt = logits.argmax(-1, keepdim=True)
        else:
            nxt = torch.multinomial(next_token_probs(logits, temperature, top_k, top_p), 1, generator=g)
        ids.append(int(nxt))
        logits = model(nxt, caches)[:, -1]                              # ONE token in, one set of logits out
    return ids
