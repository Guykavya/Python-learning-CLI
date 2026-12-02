import torch


def sinusoidal(T, C):
    """(T, C) float32: PE[t, 2i] = sin(t / 10000^(2i/C)), PE[t, 2i+1] = cos(t / 10000^(2i/C)). C must be even."""
    pos = torch.arange(T)[:, None].float()                            # (T, 1)
    i = torch.arange(0, C, 2).float()                                 # 0, 2, 4, ...: the even column indices 2i
    angle = pos / (10000 ** (i / C))                                  # (T, C/2)
    pe = torch.zeros(T, C)
    pe[:, 0::2] = torch.sin(angle)
    pe[:, 1::2] = torch.cos(angle)
    return pe
