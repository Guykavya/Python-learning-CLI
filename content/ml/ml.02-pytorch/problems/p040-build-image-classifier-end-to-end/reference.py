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
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def stratified_split(y, frac, rng):
    """Indices (rest, part): `frac` of every class goes to `part` (rounded), chosen at random."""
    rest, part = [], []
    for c in np.unique(y):
        idx = rng.permutation(np.flatnonzero(y == c))
        k = int(round(frac * len(idx)))
        part.extend(idx[:k].tolist())
        rest.extend(idx[k:].tolist())
    return np.array(sorted(rest)), np.array(sorted(part))


def load_data(X, y, seed=0):
    X = np.asarray(X, dtype=float) / 16.0
    y = np.asarray(y).astype(np.int64)
    rng = np.random.default_rng(seed)
    dev, test = stratified_split(y, 0.25, rng)
    tr_local, va_local = stratified_split(y[dev], 0.25, rng)
    train, val = dev[tr_local], dev[va_local]
    mean, std = float(X[train].mean()), float(X[train].std())

    def to_t(idx):
        return torch.tensor(((X[idx] - mean) / std).reshape(-1, 1, 8, 8), dtype=torch.float32), torch.tensor(y[idx])

    return {"train": to_t(train), "val": to_t(val), "test": to_t(test), "mean": mean, "std": std,
            "index": {"train": train, "val": val, "test": test}}


class ImageDataset(Dataset):
    def __init__(self, X, y, augment=False, seed=0):
        self.X, self.y, self.augment = X, y, augment
        self.rng = np.random.default_rng(seed)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        img = self.X[i]
        if self.augment:
            dy, dx = (int(v) for v in self.rng.integers(-1, 2, 2))
            img = torch.roll(img, shifts=(dy, dx), dims=(1, 2))
        return img, self.y[i]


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


def run_epoch(model, loader, loss_fn, optimizer=None):
    training = optimizer is not None
    model.train(training)
    total, correct, n = 0.0, 0, 0
    with torch.set_grad_enabled(training):
        for xb, yb in loader:
            logits = model(xb)
            loss = loss_fn(logits, yb)
            if training:
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
            total += loss.item() * len(yb)
            correct += (logits.argmax(1) == yb).sum().item()
            n += len(yb)
    return total / n, correct / n


def train_model(cfg, data):
    seed_everything(cfg.seed)
    Xtr, ytr = data["train"]
    Xva, yva = data["val"]
    loader = DataLoader(ImageDataset(Xtr, ytr, cfg.augment, cfg.seed), batch_size=cfg.batch_size, shuffle=True,
                        generator=torch.Generator().manual_seed(cfg.seed))
    val_loader = DataLoader(TensorDataset(Xva, yva), batch_size=256)
    model = SmallCNN(tuple(cfg.channels), dropout=cfg.dropout)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr, weight_decay=cfg.weight_decay)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=cfg.epochs)
    lf = nn.CrossEntropyLoss()
    hist, best, best_state, bad = [], float("inf"), None, 0
    for ep in range(cfg.epochs):
        tl, ta = run_epoch(model, loader, lf, opt)
        vl, va = run_epoch(model, val_loader, lf)
        sched.step()
        hist.append({"epoch": ep + 1, "train_loss": tl, "val_loss": vl, "train_acc": ta, "val_acc": va})
        if vl < best - 1e-6:
            best, bad = vl, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= cfg.patience:
                break
    model.load_state_dict(best_state)
    return model.eval(), hist


def evaluate(model, X, y, n_classes=10):
    model.eval()
    with torch.no_grad():
        p = torch.softmax(model(X), 1)
    pred, conf = p.argmax(1), p.max(1).values
    cm = torch.bincount(y * n_classes + pred, minlength=n_classes * n_classes).reshape(n_classes, n_classes)
    rows = cm.sum(1)
    recall = torch.where(rows > 0, cm.diag().double() / rows.clamp_min(1), torch.zeros(n_classes, dtype=torch.float64))
    wrong = [(int(i), int(y[i]), int(pred[i]), float(conf[i])) for i in torch.nonzero(pred != y).flatten()]
    return {"accuracy": (pred == y).sum().item() / len(y), "per_class_recall": recall.tolist(), "confusion": cm,
            "mistakes": sorted(wrong, key=lambda t: -t[3])}


def save_artifact(model, cfg, data, path):
    torch.save({"state": model.state_dict(), "config": dataclasses.asdict(cfg), "mean": data["mean"], "std": data["std"]}, path)


class Predictor:
    def __init__(self, model, mean, std):
        self.model, self.mean, self.std = model.eval(), mean, std

    @classmethod
    def load(cls, path):
        a = torch.load(path, weights_only=True)
        cfg = Config(**{**a["config"], "channels": tuple(a["config"]["channels"])})
        m = SmallCNN(cfg.channels, dropout=cfg.dropout)
        m.load_state_dict(a["state"])
        return cls(m, a["mean"], a["std"])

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
