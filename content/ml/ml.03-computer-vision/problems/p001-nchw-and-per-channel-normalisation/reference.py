import torch


def to_nchw(batch):
    return batch.permute(0, 3, 1, 2).float() / 255.0


def channel_stats(x):
    return x.mean(dim=(0, 2, 3)), x.std(dim=(0, 2, 3), correction=0)


def normalise(x, mean, std):
    return (x - mean.view(1, -1, 1, 1)) / std.view(1, -1, 1, 1)


def prepare(train_u8, val_u8):
    train, val = to_nchw(train_u8), to_nchw(val_u8)
    mean, std = channel_stats(train)
    return normalise(train, mean, std), normalise(val, mean, std), mean, std
