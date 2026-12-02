## Approach

`requires_grad = False` stops autograd from computing a parameter's gradient; the optimiser should then not even see it. Splitting
the trainable parameters by dimension puts weight decay on matrices only (biases and LayerNorm are not decayed, chapter 4.1).

## Code

```python
import torch


def _is_head(name):
    return "classifier" in name or "pooler" in name


def freeze_body(model):
    for n, p in model.named_parameters():
        p.requires_grad = _is_head(n)
    return model


def n_trainable(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def make_optimizer(model, lr, wd=0.01):
    named = [(n, p) for n, p in model.named_parameters() if p.requires_grad]
    return torch.optim.AdamW([{"params": [p for _, p in named if p.ndim >= 2], "weight_decay": wd},
                              {"params": [p for _, p in named if p.ndim < 2], "weight_decay": 0.0}], lr=lr)
```

## Complexity

`O(number of parameter tensors)`. The saving is in training: no weight gradients and no Adam state for the body (about 16 bytes per
frozen weight, chapter 6.1).

## Another way

Freeze by module: `for p in model.bert.parameters(): p.requires_grad = False`, then re-enable `model.bert.pooler`. Matching by name
is more general (it works for DistilBERT, whose head is `pre_classifier` + `classifier`, and for LoRA's parameter names). Freezing the
body and caching its features is a linear probe (chapter 3.2), which is much faster when nothing below the head trains.
