## Hint 1

What is the only number you need from the old last layer to build the new one? And which loop visits every batch-norm layer, however
deeply it is nested inside `features`?

## Hint 2

`old = model.head[-1]; model.head[-1] = nn.Linear(old.in_features, n_classes)` works because `nn.Sequential` supports item assignment.
`for m in model.modules(): if isinstance(m, nn.modules.batchnorm._BatchNorm): m.eval()` must come **after** `model.train()`, which
switches every submodule to train mode.

## Hint 3

```text
freeze_features: for p in model.features.parameters(): p.requires_grad = False; return model
adapt:           model.head[-1] = Linear(model.head[-1].in_features, n_classes)
                 if freeze: freeze_features(model); return model
train_mode:      model.train(); if bn_fixed: every _BatchNorm module .eval()
```
