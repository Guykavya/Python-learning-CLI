## Approach

TTA is an ensemble of one model over several views of the input. Each view gives a probability distribution; their average is again a
distribution and is less sensitive to the peculiarities of any single view. The model must be in eval mode, or dropout and batch norm
would make every call different, and no gradients are needed.

## Code

```python
import torch
import torch.nn.functional as F


def predict_proba(model, X, tta=False):
    model.eval()
    with torch.no_grad():
        views = [X]
        if tta:
            views.append(X.flip(3))
        return torch.stack([F.softmax(model(v), dim=1) for v in views]).mean(0)
```

## Complexity

One forward pass per view: TTA with `V` views costs `V` times the prediction time, which is its price.

## Another way

Average logits and apply one softmax: it is a geometric mean of the probabilities, sharper and slightly different. Both are used; the
statement pins the arithmetic mean so the result is a plain average of probabilities. For digits use shifts (the chapter's version),
never flips: a flipped `2` is not a `2`.
