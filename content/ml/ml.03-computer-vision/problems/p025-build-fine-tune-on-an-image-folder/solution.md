## Approach

Every step carries its context with it. The dataset fixes the class order (sorted folder names) and converts every file to the same
mode, so stray RGB files cannot break the batch. The split is per class, so every class is in every split, and seeded, so it can be
reproduced. `fit` loads the pretrained weights first and only then replaces the head; in `"head"` mode it freezes the parameters **and**
the batch-norm statistics (buffers), which is the only way to keep a pretrained extractor really unchanged. The artefact stores what a
user needs besides the weights (class names, normalisation, input size), and the `Predictor` refuses inputs it was not built for instead of
resizing them silently.

## Code

```pythonfrom pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from torch import nn

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}


# ---------- model ----------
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
def to_tensor(image, mean, std, size=None):
    """Path or PIL image -> normalised float tensor (1, H, W). Always grayscale; checks the size if given."""
    if isinstance(image, Image.Image):
        im = image.convert("L")
    else:
        with Image.open(image) as f:
            im = f.convert("L")
    if size is not None and im.size != (size, size):
        raise ValueError(f"expected a {size}x{size} image, got {im.size[0]}x{im.size[1]}")
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy((a - mean) / std)[None]


class ImageFolderDataset(torch.utils.data.Dataset):
    """root/<class name>/<image files>. Items are (tensor (1, H, W), label)."""

    def __init__(self, root, mean=0.0, std=1.0):
        root = Path(root)
        self.classes = sorted(d.name for d in root.iterdir() if d.is_dir())
        if len(self.classes) < 2:
            raise ValueError(f"need at least 2 class folders in {root}, found {len(self.classes)}")
        self.files, self.labels = [], []
        for ci, name in enumerate(self.classes):
            found = sorted(p for p in (root / name).iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)
            if not found:
                raise ValueError(f"class folder {name!r} contains no images")
            self.files += found
            self.labels += [ci] * len(found)
        self.mean, self.std = float(mean), float(std)

    def __len__(self):
        return len(self.files)

    def __getitem__(self, i):
        return to_tensor(self.files[i], self.mean, self.std), self.labels[i]


def split_indices(labels, seed=0, val=0.2, test=0.2):
    """Stratified split by item. Returns three disjoint sorted lists of indices (train, val, test)."""
    labels = np.asarray(labels)
    rng = np.random.default_rng(seed)
    tr, va, te = [], [], []
    for c in np.unique(labels):
        idx = rng.permutation(np.flatnonzero(labels == c))
        n_te, n_va = max(1, round(len(idx) * test)), max(1, round(len(idx) * val))
        te += idx[:n_te].tolist()
        va += idx[n_te:n_te + n_va].tolist()
        tr += idx[n_te + n_va:].tolist()
    return sorted(tr), sorted(va), sorted(te)


# ---------- training ----------
def train_mode(model, bn_fixed):
    model.train()
    if bn_fixed:
        for m in model.modules():
            if isinstance(m, nn.modules.batchnorm._BatchNorm):
                m.eval()


def load_bundle(bundle_path):
    return torch.load(bundle_path, weights_only=True)


def fit(bundle_path, dataset, split, strategy="head", epochs=30, seed=0):
    """Start from the pretrained bundle, new head for dataset.classes, train on split[0]. Returns the model in eval mode."""
    if strategy not in ("head", "finetune"):
        raise ValueError(f"unknown strategy {strategy!r}")
    torch.manual_seed(seed)
    bundle = load_bundle(bundle_path)
    model = SmallCNN(bundle["n_source_classes"], tuple(bundle["channels"]))
    model.load_state_dict(bundle["state_dict"])
    model.head[-1] = nn.Linear(model.head[-1].in_features, len(dataset.classes))
    X = torch.stack([dataset[i][0] for i in split[0]])
    y = torch.tensor([dataset.labels[i] for i in split[0]])
    if strategy == "head":
        for p in model.features.parameters():
            p.requires_grad = False
        opt = torch.optim.Adam(model.head.parameters(), lr=1e-2)
    else:
        opt = torch.optim.Adam([{"params": model.features.parameters(), "lr": 1e-3},
                                {"params": model.head.parameters(), "lr": 1e-2}])
    g = torch.Generator().manual_seed(seed)
    for _ in range(epochs):
        train_mode(model, bn_fixed=(strategy == "head"))
        perm = torch.randperm(len(X), generator=g)
        for i in range(0, len(X), 16):
            idx = perm[i:i + 16]
            opt.zero_grad()
            F.cross_entropy(model(X[idx]), y[idx]).backward()
            opt.step()
    model.eval()
    return model


# ---------- the artefact ----------
def save_artifact(path, model, bundle_path, classes):
    b = load_bundle(bundle_path)
    torch.save({"state_dict": model.state_dict(), "channels": tuple(b["channels"]), "classes": list(classes),
                "mean": b["mean"], "std": b["std"], "size": b["size"]}, path)


class Predictor:
    """Loads an artefact; predict(image) for a path or PIL image -> {'label': str, 'confidence': float}."""

    def __init__(self, path):
        a = torch.load(path, weights_only=True)
        self.classes, self.mean, self.std, self.size = list(a["classes"]), a["mean"], a["std"], a["size"]
        self.model = SmallCNN(len(self.classes), tuple(a["channels"]))
        self.model.load_state_dict(a["state_dict"])
        self.model.eval()

    def predict(self, image):
        x = to_tensor(image, self.mean, self.std, self.size)[None]
        with torch.no_grad():
            p = F.softmax(self.model(x), dim=1)[0]
        k = int(p.argmax())
        return {"label": self.classes[k], "confidence": float(p[k])}
```

## Complexity

Reading: one decode per image per call of `__getitem__` (`fit` reads each training image once and stacks them). Training: `epochs ·
ceil(60 / 16)` steps of a 5,000-parameter CNN on 8x8 images, well under a second.

## Another way

In a real project, follow section 9 further: pick the epoch on the validation split (keep the best `state_dict`), compare `"scratch"`,
`"head"` and two-stage fine-tuning on several seeds **on validation**, and open the test split once, for the chosen strategy only.
Add a `random_shift` augmentation to the training items (p015 shows where it belongs). With torchvision, `datasets.ImageFolder` does the
folder scan (classes sorted the same way) and `transforms` the conversion and normalisation.
