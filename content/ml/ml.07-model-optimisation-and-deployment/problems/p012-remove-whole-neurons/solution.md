## Approach

A hidden unit is one row of the matrix before it and one column of the matrix after it. If you remove the unit you must remove both,
or the shapes do not fit. The importance score (the norm of the incoming weights) is a simple heuristic: a unit whose incoming weights
are tiny produces a small pre-activation for most inputs, so removing it changes the output little.

## Code

```python
import torch
from torch import nn


def prune_neurons(model, keep):
    """Keep the `keep` hidden units of layer 1 with the largest incoming weight norm; shrink both affected matrices.

    model = Sequential(Linear, ReLU, Linear, ReLU, Linear).
    """
    l0, l2, l4 = model[0], model[2], model[4]
    idx = l0.weight.norm(dim=1).argsort(descending=True)[:keep].sort().values
    new = nn.Sequential(nn.Linear(l0.in_features, keep), nn.ReLU(),
                        nn.Linear(keep, l2.out_features), nn.ReLU(),
                        nn.Linear(l2.out_features, l4.out_features))
    with torch.no_grad():
        new[0].weight.copy_(l0.weight[idx])
        new[0].bias.copy_(l0.bias[idx])
        new[2].weight.copy_(l2.weight[:, idx])
        new[2].bias.copy_(l2.bias)
        new[4].load_state_dict(l4.state_dict())
    return new.eval()
```

## Complexity

`O(parameters)` to copy; `O(h1 log h1)` for the ranking. The result has `in*keep + keep + keep*h2 + h2 + h2*out + out` parameters, so file
size and MACs fall roughly in proportion to `keep`, with no special runtime.

## Another way

You could score units by the norm of their **outgoing** weights, by an activation statistic on real data, or prune every hidden layer
(a loop over layers). After pruning you should **fine-tune** for a few epochs (section 4.2), because the surviving units were trained
together with the removed ones.
