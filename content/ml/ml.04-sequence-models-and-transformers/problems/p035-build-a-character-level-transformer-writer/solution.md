## Approach

The project is the chapter's pieces put together behind a small, testable interface: a strict vocabulary that travels with the model,
a GPT whose attention has one code path for training and one for cached generation, a seeded training loop with the usual habits
(AdamW with decay on matrices only, warm-up and cosine decay, clipping), samplers that agree with and without the cache, and an
artefact that holds weights, vocabulary and configuration in one file. Each test guards a real failure mode: a leaking mask, a wrong
cache offset, a missing seed, a top-k that is not greedy at `k = 1`, a saved model that differs from the trained one.

## Code

```python
"""charlm: a small character-level GPT (PyTorch)."""
import dataclasses, math, random
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclasses.dataclass
class Config:
    block_size: int = 64
    n_layers: int = 3
    n_heads: int = 4
    width: int = 80
    steps: int = 2000
    batch_size: int = 32
    lr: float = 3e-3
    weight_decay: float = 0.01
    warmup: int = 50
    clip: float = 1.0
    seed: int = 0


class CharVocab:
    """Characters seen in the training text. Encoding is STRICT: an unknown character raises ValueError."""
    def __init__(self, chars):
        self.itos = list(chars)
        self.stoi = {c: i for i, c in enumerate(self.itos)}

    @classmethod
    def fit(cls, text):
        return cls(sorted(set(text)))

    def __len__(self):
        return len(self.itos)

    def encode(self, s):
        unknown = sorted({c for c in s if c not in self.stoi})
        if unknown:
            raise ValueError(f"characters not in the vocabulary: {unknown}")
        return [self.stoi[c] for c in s]

    def decode(self, ids):
        return "".join(self.itos[i] for i in ids)


# ---------- model ----------
class CausalSelfAttention(nn.Module):
    def __init__(self, C, n_heads):
        super().__init__()
        if C % n_heads:
            raise ValueError(f"width {C} must be divisible by n_heads {n_heads}")
        self.h, self.d = n_heads, C // n_heads
        self.qkv, self.proj = nn.Linear(C, 3 * C), nn.Linear(C, C)

    def forward(self, x, cache=None):
        B, T, C = x.shape
        q, k, v = (t.view(B, T, self.h, self.d).transpose(1, 2) for t in self.qkv(x).split(C, dim=2))
        if cache is not None:
            if cache["k"] is not None:
                k, v = torch.cat([cache["k"], k], dim=2), torch.cat([cache["v"], v], dim=2)
            cache["k"], cache["v"] = k, v
        S = k.shape[2]
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.d)
        allowed = torch.arange(S)[None, :] <= (torch.arange(T)[:, None] + S - T)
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
    def __init__(self, vocab_size, cfg):
        super().__init__()
        C, L = cfg.width, cfg.n_layers
        self.block_size = cfg.block_size
        self.tok, self.pos = nn.Embedding(vocab_size, C), nn.Embedding(cfg.block_size, C)
        self.blocks = nn.ModuleList([Block(C, cfg.n_heads) for _ in range(L)])
        self.ln_f = nn.LayerNorm(C)
        self.head = nn.Linear(C, vocab_size, bias=False)
        self.head.weight = self.tok.weight
        self.apply(self._init)
        for n, p in self.named_parameters():
            if n.endswith("proj.weight") or n.endswith("mlp.2.weight"):
                nn.init.normal_(p, mean=0.0, std=0.02 / math.sqrt(2 * L))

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
        x = self.tok(idx) + self.pos(torch.arange(start, start + T))
        for i, blk in enumerate(self.blocks):
            x = blk(x, None if caches is None else caches[i])
        return self.head(self.ln_f(x))


# ---------- training ----------
def seed_everything(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)


def get_batch(data, B, T, gen):
    ix = torch.randint(0, len(data) - T - 1, (B,), generator=gen)
    return torch.stack([data[i:i + T] for i in ix]), torch.stack([data[i + 1:i + T + 1] for i in ix])


@torch.no_grad()
def eval_loss(model, data, T, B=64, n_batches=40, seed=123):
    model.eval()
    gen = torch.Generator().manual_seed(seed)
    total = 0.0
    for _ in range(n_batches):
        x, y = get_batch(data, B, T, gen)
        total += F.cross_entropy(model(x).reshape(-1, model.tok.num_embeddings), y.reshape(-1)).item()
    return total / n_batches


def make_optimizer(model, cfg):
    decay = [p for p in model.parameters() if p.dim() >= 2]               # matrices and embeddings
    no_decay = [p for p in model.parameters() if p.dim() < 2]             # biases and layer-norm parameters
    return torch.optim.AdamW([{"params": decay, "weight_decay": cfg.weight_decay}, {"params": no_decay, "weight_decay": 0.0}], lr=cfg.lr)


def train(model, train_data, val_data, cfg, log_every=0):
    seed_everything(cfg.seed)
    gen = torch.Generator().manual_seed(cfg.seed)
    opt = make_optimizer(model, cfg)
    lr_at = lambda s: min(1.0, (s + 1) / cfg.warmup) * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * s / cfg.steps)))
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_at)
    V, hist = model.tok.num_embeddings, []
    for step in range(cfg.steps):
        model.train()
        x, y = get_batch(train_data, cfg.batch_size, cfg.block_size, gen)
        loss = F.cross_entropy(model(x).reshape(-1, V), y.reshape(-1))
        opt.zero_grad(); loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.clip)
        opt.step(); sched.step()
        hist.append(loss.item())
        if log_every and (step + 1) % log_every == 0:
            print(f"  step {step + 1:>5}  train {np.mean(hist[-log_every:]):.3f}  val {eval_loss(model, val_data, cfg.block_size):.3f}")
    return hist


# ---------- generation ----------
def next_token_probs(logits, temperature=1.0, top_k=None, top_p=None):
    if temperature <= 0:
        raise ValueError("temperature must be > 0 (use greedy=True for argmax decoding)")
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
def generate(model, prompt_ids, n_new, greedy=False, temperature=1.0, top_k=None, top_p=None, seed=0, use_cache=True):
    """Returns prompt + n_new ids. With use_cache the total length must fit in block_size; without it the window slides."""
    if not prompt_ids:
        raise ValueError("the prompt must contain at least one token")
    model.eval()
    g = torch.Generator().manual_seed(seed)
    ids = list(prompt_ids)
    caches = model.new_caches() if use_cache else None
    if use_cache and len(ids) + n_new > model.block_size:
        raise ValueError(f"prompt + new tokens ({len(ids) + n_new}) exceed block_size {model.block_size}; use use_cache=False")
    logits = model(torch.tensor([ids if use_cache else ids[-model.block_size:]]), caches)[:, -1]
    for _ in range(n_new):
        if greedy:
            nxt = logits.argmax(-1, keepdim=True)
        else:
            nxt = torch.multinomial(next_token_probs(logits, temperature, top_k, top_p), 1, generator=g)
        ids.append(int(nxt))
        if use_cache:
            logits = model(nxt, caches)[:, -1]
        else:
            logits = model(torch.tensor([ids[-model.block_size:]]))[:, -1]
    return ids


# ---------- the artefact ----------
def save_artifact(path, model, vocab, cfg):
    torch.save({"state_dict": model.state_dict(), "chars": vocab.itos, "config": dataclasses.asdict(cfg)}, path)


class Writer:
    """Loads an artefact and writes text. Validates the prompt."""
    def __init__(self, path):
        a = torch.load(path, weights_only=True)
        self.cfg = Config(**a["config"])
        self.vocab = CharVocab(a["chars"])
        self.model = GPT(len(self.vocab), self.cfg)
        self.model.load_state_dict(a["state_dict"])
        self.model.eval()

    def write(self, prompt, n_chars=100, **kw):
        ids = generate(self.model, self.vocab.encode(prompt), n_chars, **kw)
        return self.vocab.decode(ids)
```

## Complexity

Training: `steps × batch_size × block_size` positions, each layer O(T · C² + T² · C). Generation with the cache: one position per new
token; without it, up to `block_size` positions per token. The overfit test (300 steps, C = 32, 2 layers) takes about 4 to 6 seconds
on one CPU thread.

## Another way

Section 9.7 lists the natural next steps: dropout and weight decay at longer training, a BPE tokeniser (compare in bits per
character, not loss per token), sinusoidal against learned positions, scaling width against depth, a command-line `train.py` with
checkpoints.
