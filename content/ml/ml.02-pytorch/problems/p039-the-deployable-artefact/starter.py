import numpy as np
import torch
from torch import nn


class SmallCNN(nn.Module):
    def __init__(self, channels=(16, 32), n_classes=10, dropout=0.0):
        super().__init__()
        c1, c2 = channels
        self.features = nn.Sequential(
            nn.Conv2d(1, c1, 3, padding=1), nn.BatchNorm2d(c1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(c1, c2, 3, padding=1), nn.BatchNorm2d(c2), nn.ReLU(), nn.MaxPool2d(2))
        self.head = nn.Sequential(nn.Flatten(), nn.Dropout(dropout), nn.Linear(c2 * 2 * 2, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


def save_artifact(model, cfg, mean, std, path):
    """One file: state_dict, config dict, mean, std (plain types only)."""
    torch.save(model, path)


class Predictor:
    def __init__(self, model, mean, std):
        self.model, self.mean, self.std = model, mean, std

    @classmethod
    def load(cls, path):
        raise NotImplementedError("rebuild SmallCNN(**cfg), load the weights, return cls(model, mean, std)")

    def predict(self, images):
        """(8, 8) or (N, 8, 8) raw pixels 0..16 -> (classes, confidences) as NumPy arrays; ValueError on bad input."""
        raise NotImplementedError
