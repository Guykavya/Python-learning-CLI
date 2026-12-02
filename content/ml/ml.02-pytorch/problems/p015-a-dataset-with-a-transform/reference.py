import numpy as np
import torch
from torch.utils.data import Dataset


class DigitImages(Dataset):
    def __init__(self, X, y, augment=False, seed=0):
        self.X, self.y, self.augment = X.reshape(-1, 1, 8, 8), y, augment
        self.rng = np.random.default_rng(seed)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        img = self.X[i]
        if self.augment:
            dy, dx = self.rng.integers(-1, 2, 2)
            img = torch.roll(img, shifts=(int(dy), int(dx)), dims=(1, 2))
        return img, self.y[i]
