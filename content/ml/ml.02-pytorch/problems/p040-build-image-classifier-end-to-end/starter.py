import dataclasses
import random

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset, TensorDataset


@dataclasses.dataclass
class Config:
    seed: int = 0
    epochs: int = 20
    lr: float = 3e-3
    weight_decay: float = 1e-2
    batch_size: int = 32
    augment: bool = False
    channels: tuple = (16, 32)
    dropout: float = 0.2
    patience: int = 6


def seed_everything(seed):
    raise NotImplementedError("seed random, numpy and torch")


def load_data(X, y, seed=0):
    """Stratified, seeded train/val/test split; normalise every split with the TRAINING mean and std.
    Returns {"train": (X, y), "val": ..., "test": ..., "mean": float, "std": float, "index": {...}}."""
    raise NotImplementedError


class ImageDataset(Dataset):
    def __init__(self, X, y, augment=False, seed=0):
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError

    def __getitem__(self, i):
        raise NotImplementedError


class SmallCNN(nn.Module):
    def __init__(self, channels=(16, 32), n_classes=10, dropout=0.0):
        super().__init__()
        raise NotImplementedError("two conv stages + a Flatten/Dropout/Linear head (p032)")

    def forward(self, x):
        raise NotImplementedError


def run_epoch(model, loader, loss_fn, optimizer=None):
    raise NotImplementedError


def train_model(cfg, data):
    """Returns (model in eval mode, history list of per-epoch dicts)."""
    raise NotImplementedError


def evaluate(model, X, y):
    """{"accuracy", "per_class_recall", "confusion", "mistakes"}."""
    raise NotImplementedError


def save_artifact(model, cfg, data, path):
    raise NotImplementedError


class Predictor:
    def __init__(self, model, mean, std):
        raise NotImplementedError

    @classmethod
    def load(cls, path):
        raise NotImplementedError

    def predict(self, images):
        raise NotImplementedError
