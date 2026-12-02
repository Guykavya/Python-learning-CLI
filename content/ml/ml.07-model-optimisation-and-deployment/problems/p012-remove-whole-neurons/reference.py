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
