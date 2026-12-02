# Replace the head and freeze

Chapter sections 8.3 and 9.3. The transfer-learning recipe: load the pretrained network, **replace the head** with a fresh one for your
classes, **freeze** the feature extractor, and keep the frozen extractor's batch-norm layers in **eval mode** while training, because
`requires_grad=False` does not stop their running statistics from moving.

The models here have attributes `features` and `head`, and the last layer of `head` is an `nn.Linear` (`model.head[-1]`). Write in
`solution.py`:

- `freeze_features(model)`: set `requires_grad = False` on every parameter of `model.features`; return the model.
- `adapt(model, n_classes, freeze)`: replace `model.head[-1]` by a new `nn.Linear` with the same `in_features` and `n_classes` outputs
  (fresh random weights); if `freeze` is true, freeze the features. Do not touch the features' weights. Return the model (the same
  object).
- `train_mode(model, bn_fixed)`: `model.train()`; if `bn_fixed`, then put every batch-norm layer (`nn.BatchNorm1d/2d/3d`, i.e. every
  `nn.modules.batchnorm._BatchNorm`) back into eval mode. Other layers (dropout) stay in train mode.

The test "pretrains" the chapter's `SmallCNN` itself on the digits 0-4 (150 steps, well under a second), then adapts it to 5 classes and
checks that one training step with `train_mode(model, bn_fixed=True)` changes the head and leaves the whole extractor (weights **and**
batch-norm statistics) exactly as it was. Use only torch (no scikit-learn, SciPy or pandas, M1).

## Example

```python
m = adapt(pretrained, n_classes=5, freeze=True)
m.head[-1]                                                     # Linear(in_features=32, out_features=5, bias=True)
sum(p.numel() for p in m.parameters() if p.requires_grad)      # 165 = 32 * 5 + 5: only the new head trains
train_mode(m, bn_fixed=True)
m.training, m.features[0][1].training, m.head[2].training      # (True, False, True): the model trains, its BatchNorm does not
```
