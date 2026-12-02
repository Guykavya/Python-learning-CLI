import torch
import torch.nn.functional as F


def next_token_probs(logits, temperature=1.0, top_k=None, top_p=None):
    """logits: (B, V). Returns the distribution the next token is drawn from after all filters, (B, V)."""
    return F.softmax(logits, -1)                                       # TODO: temperature, top-k, top-p
