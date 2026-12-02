# Build: image classifier end to end

Chapter section 11 (the project), using everything from sections 1–10. Build the chapter's `imgclf` module as `solution.py`: a small,
honest, end-to-end classifier for the 8×8 digits that you could hand to someone else. The test (`fixtures/digits.npz`, loaded by the
test) passes the raw data in; your code never reads files and never imports sklearn, pandas or scipy (with torch they exceed the
course's 1 GiB memory cap).

## What `solution.py` must contain

```python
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
```

1. `seed_everything(seed)`: Python, NumPy and torch (p029).
2. `load_data(X, y, seed=0)`: `X` uint8 `(N, 64)` pixels 0–16, `y` labels 0–9. Return a dict:
   - `"train"`, `"val"`, `"test"`: each a pair `(images float32 (n, 1, 8, 8), labels long (n,))`;
   - `"mean"`, `"std"`: Python floats, the mean and (population) std of the **training** pixels after dividing by 16;
   - `"index"`: `{"train": ..., "val": ..., "test": ...}`, the row numbers of `X` in each split (arrays or lists).
   The split is **stratified** and seeded (`np.random.default_rng(seed)`): for every class, 25% of its rows (rounded) go to test; of the
   rest, 25% of every class go to validation; the remainder is training. Every image is `(pixels / 16 - mean) / std` with the
   **training** mean and std, for all three splits.
3. `ImageDataset(X, y, augment=False, seed=0)`: items `(image, label)`; with `augment` a random one-pixel `torch.roll` per fetch (p015).
4. `SmallCNN(channels=(16, 32), n_classes=10, dropout=0.0)` (p032).
5. `run_epoch(model, loader, loss_fn, optimizer=None)` (p021).
6. `train_model(cfg, data)` → `(model, history)`: `seed_everything(cfg.seed)`; a shuffling `DataLoader` over `ImageDataset(train,
   augment=cfg.augment)` with a generator seeded by `cfg.seed`; `SmallCNN(cfg.channels, dropout=cfg.dropout)`; `AdamW(lr,
   weight_decay)`; `CosineAnnealingLR(T_max=cfg.epochs)` stepped once per epoch; early stopping on the validation loss with `patience`
   and the best weights restored (p022). `history` is a list of per-epoch dicts with at least `"val_loss"`. Return the model in eval mode.
7. `evaluate(model, X, y)` → dict with `"accuracy"` (float), `"per_class_recall"` (list of 10 floats, 0 for an empty class),
   `"confusion"` (10×10 counts, `[true, predicted]`) and `"mistakes"`: a list of `(index, true, predicted, confidence)` for every wrong
   prediction, the most confident first (p024).
8. `save_artifact(model, cfg, data, path)` and `Predictor` with `Predictor(model, mean, std)`, `Predictor.load(path)` and
   `predict(images)` exactly as in p039 (config saved with `dataclasses.asdict(cfg)`; raw pixels 0–16 of shape `(8, 8)` or
   `(N, 8, 8)`; `ValueError` on any other shape or on values that are not finite or outside `[0, 16]`).

## What the tests check (chapter section 11.3)

Splits disjoint, complete and stratified; normalisation from training data only; augmentation only when asked; output shape; every
parameter receives a gradient; initial loss near ln 10; the model can overfit one batch; train mode random, eval mode deterministic,
batched = single; same seed → identical weights, different seed → different; test accuracy ≥ 0.85 after `Config(epochs=8)` (about 256
steps; the reference reaches 0.97–0.99); `evaluate`'s report; artefact round trip and input validation.

## Example

```python
data = load_data(X_raw, y_raw, seed=0)
len(data["train"][1]), len(data["val"][1]), len(data["test"][1])      # (1010, 337, 450)
model, hist = train_model(Config(epochs=8, patience=4), data)
evaluate(model, *data["test"])["accuracy"]                            # about 0.98
save_artifact(model, Config(epochs=8, patience=4), data, "digits.pt")
Predictor.load("digits.pt").predict(X_raw[:3].reshape(3, 8, 8))       # (array([0, 1, 2]), array([0.99..., ...]))
```

After the tests pass, do the chapter's hand-in list (section 11.7): the error analysis, a three-seed comparison of two design choices,
and a short model card.
