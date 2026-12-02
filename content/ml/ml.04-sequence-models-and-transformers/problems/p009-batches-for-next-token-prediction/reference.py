import torch


def get_batch(data, B, T, gen):
    """data: 1-D long tensor of token ids. Returns x, y of shape (B, T); y is x shifted by one position."""
    ix = torch.randint(0, len(data) - T - 1, (B,), generator=gen)
    x = torch.stack([data[i:i + T] for i in ix])
    y = torch.stack([data[i + 1:i + T + 1] for i in ix])
    return x, y
