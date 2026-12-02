import torch


def to_nchw(batch):
    """uint8 (N, H, W, C) -> float32 (N, C, H, W) in [0, 1]."""
    return batch.float()                                    # TODO: move the channel axis and scale


def channel_stats(x):
    """Per-channel (mean, population std) of a float (N, C, H, W) tensor, each of shape (C,)."""
    C = x.shape[1]
    return torch.zeros(C), torch.ones(C)                    # TODO


def normalise(x, mean, std):
    """(x - mean) / std per channel."""
    return x.clone()                                        # TODO


def prepare(train_u8, val_u8):
    """Return (train_x, val_x, mean, std): statistics from the TRAINING batch only."""
    train, val = to_nchw(train_u8), to_nchw(val_u8)
    mean, std = channel_stats(train)
    return train, val, mean, std                            # TODO: normalise both
