# Top-p by hand

Chapter section 8.2. Top-p (nucleus) sampling keeps the smallest set of most likely tokens whose probabilities add up to at least `p`,
then renormalises. The chapter's rule keeps a token when the mass of the tokens **before** it (in descending order) is at most `top_p`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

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
        drop = (p.cumsum(-1) - p) > top_p                  # tokens that come AFTER the nucleus is already full
        logits = torch.full_like(logits, float("-inf")).scatter(-1, si, sl.masked_fill(drop, float("-inf")))
    return F.softmax(logits, -1)


probs = torch.tensor([[0.5, 0.2, 0.15, 0.1, 0.05]], dtype=torch.float64)
logits = probs.log()                                       # softmax(log p) = p
for kw in ({"top_p": 0.8}, {"top_p": 0.9}, {"top_p": 0.3}, {"top_k": 2}):
    out = next_token_probs(logits, **kw)[0]
    kept = [i for i in range(5) if out[i] > 0]
    print(kw, "kept", kept, "probs", " ".join(f"{out[i].item():.4f}" for i in kept))
```

`softmax(log p)` gives back `p` (the probabilities already sum to 1). A dict prints like `{'top_p': 0.8}`.

## Example

For probabilities `[0.6, 0.4]` and `top_p = 0.5`: the mass before token 0 is 0 (keep), before token 1 it is 0.6 > 0.5 (drop), so the
line would be `{'top_p': 0.5} kept [0] probs 1.0000`.

## After you answer

With `top_p = 0.8`, the kept mass is 0.85, more than 0.8. Why does the rule keep the token that crosses the threshold?
