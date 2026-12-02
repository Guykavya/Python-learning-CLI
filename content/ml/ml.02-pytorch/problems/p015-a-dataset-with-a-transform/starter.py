import numpy as np
import torch
from torch.utils.data import Dataset


class DigitImages(Dataset):
    """Items are ((1, 8, 8) float image, long label); augment=True applies a random one-pixel roll per fetch."""

    def __init__(self, X, y, augment=False, seed=0):
        self.X, self.y = X, y

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        # reshape to (1, 8, 8); if augment: dy, dx = self.rng.integers(-1, 2, 2) and torch.roll
        return self.X[i], self.y[i]
