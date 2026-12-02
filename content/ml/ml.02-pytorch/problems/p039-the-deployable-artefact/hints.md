## Hint 1

What does the Predictor need to know that is **not** in the `state_dict`? (Think: how to rebuild the architecture, and how training
prepared its inputs.) Which of those are plain Python values that `weights_only=True` will accept?

## Hint 2

Save `{"state": model.state_dict(), "config": dict(cfg), "mean": float(mean), "std": float(std)}`. In `load`, `SmallCNN(**cfg)` rebuilds
the model (turn `channels` back into a tuple if it came back as a list). In `predict`: `np.asarray(images, dtype=float)`, add a batch
axis for one `(8, 8)` image, validate, normalise, add the channel axis `[:, None]`, then `softmax`, `argmax` and `max`.

## Hint 3

```text
predict(images):
    a = asarray(images, float); if a.shape == (8, 8): a = a[None]
    if a.ndim != 3 or a.shape[1:] != (8, 8): raise ValueError
    if not all finite or min < 0 or max > 16: raise ValueError
    x = tensor(((a / 16 - mean) / std)[:, None], float32)
    eval mode; no_grad: p = softmax(model(x), 1)
    return p.argmax(1).numpy(), p.max(1).values.numpy()
```
