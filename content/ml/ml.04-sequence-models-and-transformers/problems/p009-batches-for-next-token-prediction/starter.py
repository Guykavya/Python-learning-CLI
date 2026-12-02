import torch


def get_batch(data, B, T, gen):
    """data: 1-D long tensor of token ids. Returns x, y of shape (B, T); y is x shifted by one position."""
    ix = torch.randint(0, len(data) - T - 1, (B,), generator=gen)
    x = torch.stack([data[i:i + T] for i in ix])
    y = x.clone()                                                         # TODO: the targets are the NEXT tokens
    return x, y
