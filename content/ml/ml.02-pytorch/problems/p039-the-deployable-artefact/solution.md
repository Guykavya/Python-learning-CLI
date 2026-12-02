## Approach

The artefact holds three things: the weights (`state_dict`, including batch norm's running statistics), the architecture's config, and
the input preparation (mean and std from training). All are tensors or plain values, so the safe loader accepts the file. The
`Predictor` is the only door into the model: it validates the input, prepares it exactly like training did, and runs the model in eval
mode without a graph. Validation turns silent garbage (a flat row reshaped wrongly, pixels on a 0–255 scale) into a clear error.

## Code

```python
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
```

## Cost

The file is the size of the weights (a few KB here). `predict` is one batched forward pass.

## Another way

Store the config as a dataclass turned into a dict (`dataclasses.asdict(cfg)`), as the chapter does, and the library version as
`str(torch.__version__)` (a `TorchVersion` object is refused by `weights_only=True`). For deployment without Python code for the model,
export with `torch.onnx.export` (ml.06), which stores the graph as well as the weights.
