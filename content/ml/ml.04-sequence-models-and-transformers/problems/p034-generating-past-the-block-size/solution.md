## Approach

The model only knows positions `0 … block_size - 1`, so the context is cropped to the most recent `block_size` tokens before every
step. Older tokens fall out of the window: the model genuinely forgets them, which is the price of a fixed context. Because the window
is always re-fed from position 0, the cropped context gets positions `0 … 7` again; that is what the model was trained on.

## Code

```python

import torch
import torch.nn.functional as F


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
def generate(model, prompt_ids, n_new, greedy=False, temperature=1.0, top_k=None, top_p=None, seed=0):
    """Returns prompt + n_new ids. Without a cache: each step feeds the last model.block_size ids (a sliding window)."""
    if not prompt_ids:
        raise ValueError("the prompt must contain at least one token")
    model.eval()
    g = torch.Generator().manual_seed(seed)
    ids = list(prompt_ids)
    for _ in range(n_new):
        context = torch.tensor([ids[-model.block_size:]])              # crop to the last block_size tokens
        logits = model(context)[:, -1]                                  # (1, V): the last position predicts the next token
        if greedy:
            nxt = int(logits.argmax(-1))
        else:
            nxt = int(torch.multinomial(next_token_probs(logits, temperature, top_k, top_p), 1, generator=g))
        ids.append(nxt)
    return ids
```

## Complexity

Each step runs the model on at most `block_size` positions: O(n_new · block_size) positions in total, and attention costs
O(block_size²) per step. A KV cache (problem 32) cannot slide this window directly, because every position embedding would shift; that
is why the chapter's `generate(..., use_cache=True)` refuses texts longer than `block_size`.

## Another way

Relative position schemes (RoPE, ALiBi) make the window slide naturally with a cache: positions are relative, so dropping the oldest
key does not change the others. Production systems combine them with "attention sinks" (keep the first few tokens) to generate
indefinitely.
