# Freeze all but the head

Chapter sections 5.5 and 9.2. Training only the head (the new classifier and the pooler in front of it) is the cheapest kind of
fine-tuning: the body's 11 million weights stay as they were, and only about 66,000 train (BERT-mini). The chapter's project
recognises the head by name:

```python
def _is_head(name):
    return "classifier" in name or "pooler" in name
```

Write four functions:

1. `_is_head(name)` as above;
2. `freeze_body(model)`: set `requires_grad = _is_head(name)` for every named parameter; return the model;
3. `n_trainable(model)`: the number of trainable parameters (count elements, not tensors);
4. `make_optimizer(model, lr, wd=0.01)`: `torch.optim.AdamW` over the **trainable parameters only**, in two groups: weight decay `wd`
   for parameters with `ndim >= 2`, 0 for the others.

The tests use a tiny BERT (hidden size 32, 2 labels): the pooler has `32 · 32 + 32` parameters and the classifier `32 · 2 + 2`. They
take a few optimiser steps and check that the body did not move and the head did. Use only torch and transformers (no scikit-learn,
SciPy, pandas or `datasets`).

## Example

```python
model = freeze_body(tiny_bert())
n_trainable(model)                                   # 1122 = 1056 (pooler) + 66 (classifier)
sum(len(g["params"]) for g in make_optimizer(model, 1e-2).param_groups)   # 4 tensors
```
