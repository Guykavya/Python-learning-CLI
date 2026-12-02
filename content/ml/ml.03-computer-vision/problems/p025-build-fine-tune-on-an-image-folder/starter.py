from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from torch import nn

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}


# ---------- model: the checkpoint's documented architecture (keep it exactly like this) ----------
def conv_block(c_in, c_out, pool=False):
    layers = [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]
    if pool:
        layers.append(nn.MaxPool2d(2))
    return nn.Sequential(*layers)


class SmallCNN(nn.Module):
    def __init__(self, n_classes=10, channels=(16, 32)):
        super().__init__()
        c1, c2 = channels
        self.features = nn.Sequential(conv_block(1, c1, pool=True), conv_block(c1, c2))
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.0), nn.Linear(c2, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


# ---------- data ----------
class ImageFolderDataset(torch.utils.data.Dataset):
    """root/<class name>/<image files>. Items are (normalised float32 tensor (1, H, W), label)."""

    def __init__(self, root, mean=0.0, std=1.0):
        self.classes, self.files, self.labels = [], [], []      # TODO: scan the class folders
        self.mean, self.std = mean, std

    def __len__(self):
        return len(self.files)

    def __getitem__(self, i):
        raise NotImplementedError("TODO: open the file, convert('L'), scale to [0, 1], normalise, shape (1, H, W)")


def split_indices(labels, seed=0, val=0.2, test=0.2):
    """Stratified split: three disjoint sorted lists of indices (train, val, test)."""
    return [], [], []                                           # TODO


# ---------- training ----------
def fit(bundle_path, dataset, split, strategy="head", epochs=30, seed=0):
    """Load the pretrained bundle, give it a new head for dataset.classes, train on split[0]; return the model in eval mode."""
    return SmallCNN(len(dataset.classes) or 1).eval()          # TODO


# ---------- the artefact ----------
def save_artifact(path, model, bundle_path, classes):
    """Save weights, channels, class names, mean, std and size in one file."""
    pass                                                        # TODO


class Predictor:
    """Loads an artefact; predict(image) for a path or a PIL image -> {'label': str, 'confidence': float}."""

    def __init__(self, path):
        self.path = path                                        # TODO

    def predict(self, image):
        return {"label": "", "confidence": 0.0}                 # TODO
