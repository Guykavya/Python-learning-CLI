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
    torch.save({"state": model.state_dict(), "config": dict(cfg), "mean": float(mean), "std": float(std)}, path)


class Predictor:
    def __init__(self, model, mean, std):
        self.model, self.mean, self.std = model.eval(), mean, std

    @classmethod
    def load(cls, path):
        a = torch.load(path, weights_only=True)
        cfg = dict(a["config"])
        cfg["channels"] = tuple(cfg["channels"])
        model = SmallCNN(**cfg)
        model.load_state_dict(a["state"])
        return cls(model, a["mean"], a["std"])

    def predict(self, images):
        a = np.asarray(images, dtype=float)
        if a.shape == (8, 8):
            a = a[None]
        if a.ndim != 3 or a.shape[1:] != (8, 8):
            raise ValueError(f"expected images of shape (8, 8) or (N, 8, 8), got {np.asarray(images).shape}")
        if not np.isfinite(a).all() or a.min() < 0 or a.max() > 16:
            raise ValueError("pixel values must be finite and between 0 and 16")
        x = torch.tensor(((a / 16.0 - self.mean) / self.std)[:, None], dtype=torch.float32)
        self.model.eval()
        with torch.no_grad():
            p = torch.softmax(self.model(x), 1)
        return p.argmax(1).numpy(), p.max(1).values.numpy()
