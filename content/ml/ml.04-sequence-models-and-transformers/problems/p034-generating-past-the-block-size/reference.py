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
