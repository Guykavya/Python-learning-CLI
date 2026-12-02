# The deployable artefact

Chapter sections 11.6 and 7.3. A model is deployable when **one file** holds everything needed to rebuild it and to prepare its input
the same way training did: the weights, the configuration of the architecture, and the normalisation statistics. Loading must work
with `torch.load(path, weights_only=True)`, which accepts only tensors and plain Python values (numbers, strings, lists, tuples, dicts).

Your `solution.py` contains this `SmallCNN` (from section 9.3; copy it):

```python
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
```

Write:

1. `save_artifact(model, cfg, mean, std, path)`: `cfg` is a dict like `{"channels": (16, 32), "n_classes": 10, "dropout": 0.2}`;
   `mean`, `std` are the floats used in training: `x = (pixels / 16 - mean) / std`. Save **one** dict with the `state_dict`, the config,
   the mean and the std (plain types only).
2. `class Predictor` with
   - `Predictor(model, mean, std)`: keep the model **in eval mode**;
   - `Predictor.load(path)` (a `@classmethod`): rebuild `SmallCNN(**cfg)`, load the weights, return a `Predictor`;
   - `predict(images)`: `images` are raw pixels 0–16 (any numeric array or nested list), shape `(8, 8)` for one image or `(N, 8, 8)`.
     Normalise exactly as in training, run the model without a graph, and return `(classes, confidences)`: two NumPy arrays of length `N`
     (the argmax class and its softmax probability).
   - Raise `ValueError` for any other shape (including flat `(N, 64)` rows), and for values that are not finite or outside `[0, 16]`.

## Example

```python
save_artifact(model, {"channels": (8, 16), "n_classes": 10, "dropout": 0.2}, 0.30, 0.38, tmp / "digits.pt")
pred = Predictor.load(tmp / "digits.pt")
cls, conf = pred.predict(raw_images)       # raw_images: (12, 8, 8) uint8, 0..16
cls.shape, conf.shape                      # ((12,), (12,))
pred.predict(raw_images[0])[0].shape       # (1,)
pred.predict(np.full((8, 8), 99))          # ValueError: pixel values must be finite and between 0 and 16
```
