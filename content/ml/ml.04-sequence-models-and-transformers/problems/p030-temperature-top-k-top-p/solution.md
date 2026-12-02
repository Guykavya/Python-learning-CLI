## Approach

All three filters work on logits and end with one softmax, so the result is always a proper distribution. Temperature comes first
because it changes the probabilities that top-p measures: the nucleus of a sharpened distribution is smaller. Top-k is a fixed-size cut;
top-p adapts to the model's confidence (one token when it is sure, many when it is not). The "mass before" rule guarantees the first
token always survives, so the result can never be all `-inf`.

## Code

```python

import torch
import torch.nn.functional as F


def next_token_probs(logits, temperature=1.0, top_k=None, top_p=None):
    """logits: (B, V). Returns the distribution the next token is drawn from after all filters, (B, V)."""
    if temperature <= 0:
        raise ValueError("temperature must be > 0 (use greedy decoding for argmax)")
    logits = logits / temperature                                       # 1. temperature first
    if top_k is not None:                                               # 2. keep the k largest (ties with the k-th are kept)
        kth = logits.topk(min(top_k, logits.shape[-1])).values[:, -1, None]
        logits = logits.masked_fill(logits < kth, float("-inf"))
    if top_p is not None:                                               # 3. the nucleus: smallest set whose mass reaches top_p
        sl, si = logits.sort(descending=True)
        p = F.softmax(sl, -1)
        drop = (p.cumsum(-1) - p) > top_p                               # mass BEFORE this token already exceeds top_p
        logits = torch.full_like(logits, float("-inf")).scatter(-1, si, sl.masked_fill(drop, float("-inf")))
    return F.softmax(logits, -1)
```

## Complexity

O(B · V log V) for the sort in top-p; O(B · V log k) for top-k; O(B · V) otherwise.

## Another way

Some libraries (Hugging Face `generate`) apply temperature, then top-k, then top-p as separate "logits processors", the same order.
**Min-p** sampling keeps tokens whose probability is at least a fraction of the top token's, and **repetition penalty** lowers the
logits of tokens already generated (chapter 8.5, try-it 3).
