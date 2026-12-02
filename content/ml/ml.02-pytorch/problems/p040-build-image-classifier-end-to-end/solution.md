## Approach

The project is the module in one file, assembled from parts already tested in this module: the dataset (p015), the CNN (p032), the
epoch loop (p021), early stopping (p022), the confusion matrix (p024), seeding (p029) and the artefact (p039). Two new pieces:

- **A stratified split by hand.** Per class, shuffle that class's rows with one seeded generator and cut 25% off. Doing this per class
  keeps the class proportions in every split; the generator makes it repeatable. Returning the row numbers lets anyone check that the
  splits are disjoint and complete.
- **Normalisation without leakage.** One scalar mean and std from the training pixels only, applied unchanged to validation, test and
  (through the artefact) to production inputs.

The tests are the chapter's property tests: they check what must be true of any correct classifier (shapes, gradient flow, initial loss,
memorising one batch, determinism, no leakage) rather than one exact number.

## Code

```python
def stratified_split(y, frac, rng):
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
```

`seed_everything`, `ImageDataset`, `SmallCNN`, `run_epoch`, `save_artifact` (with `dataclasses.asdict(cfg)`) and `Predictor` are the
versions of p029, p015, p032, p021 and p039; `Predictor.load` rebuilds `Config(**saved)` with `channels` turned back into a tuple.

## Cost

Training: about 32 steps per epoch on 1,010 images, a second or two for 8 epochs on one CPU thread. The artefact is a few tens of KB.

## Another way

Split the file into a package (`data.py`, `model.py`, `train.py`, `serve.py`) once it grows, and keep the property tests as the contract
between the parts. Replace the hand-written stratified split with `sklearn.model_selection.train_test_split(..., stratify=y)` in a
project that does not import torch in the same process. Log every run (`experiment_record` of section 11.2, or MLflow in ml.06).
