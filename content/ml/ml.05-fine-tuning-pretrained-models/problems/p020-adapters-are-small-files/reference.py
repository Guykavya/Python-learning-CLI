import math

import torch
from torch import nn



class LoRALinear(nn.Module):
    """A frozen Linear plus a trainable low-rank update: base(x) + (alpha / r) * x A^T B^T."""

    def __init__(self, base: nn.Linear, r=8, alpha=16, dropout=0.0):
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad = False                                         # the pretrained weights stay fixed
        self.r, self.scale = r, alpha / r
        self.A = nn.Parameter(torch.empty(r, base.in_features))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))
        self.B = nn.Parameter(torch.zeros(base.out_features, r))            # zero: delta W starts at 0
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        return self.base(x) + (self.drop(x) @ self.A.T @ self.B.T) * self.scale

    def merged(self):
        """A plain nn.Linear with weight W + scale * B @ A (same outputs, no extra cost)."""
        lin = nn.Linear(self.base.in_features, self.base.out_features, bias=self.base.bias is not None)
        with torch.no_grad():
            lin.weight.copy_(self.base.weight + self.scale * self.B @ self.A)
            if self.base.bias is not None:
                lin.bias.copy_(self.base.bias)
        return lin



def add_lora(model, targets=("query", "value"), r=8, alpha=16, dropout=0.0):
    """Freeze everything, wrap every nn.Linear child named in `targets` in a LoRALinear, unfreeze the classifier. In place."""
    for p in model.parameters():
        p.requires_grad = False
    for _, mod in list(model.named_modules()):
        for child_name, child in list(mod.named_children()):
            if child_name in targets and isinstance(child, nn.Linear):
                setattr(mod, child_name, LoRALinear(child, r, alpha, dropout))
    for p in model.classifier.parameters():
        p.requires_grad = True                                              # the new head must be trained
    return model


def save_adapter(model, path):
    """torch.save a {name: tensor} dict of the TRAINABLE parameters only."""
    torch.save({n: p.detach().clone() for n, p in model.named_parameters() if p.requires_grad}, path)


def load_adapter(model, path):
    """Load the adapter into a model with the same LoRA structure; ValueError on keys the model does not have."""
    state = torch.load(path, weights_only=True)
    result = model.load_state_dict(state, strict=False)
    if result.unexpected_keys:
        raise ValueError(f"the adapter does not fit this model: {result.unexpected_keys}")
    return model
