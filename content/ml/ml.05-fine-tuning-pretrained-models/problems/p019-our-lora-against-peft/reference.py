import math

import torch
from torch import nn
from peft import LoraConfig, get_peft_model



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


def peft_lora(model, r, alpha):
    """get_peft_model with LoRA r/alpha on query and value, no dropout, task SEQ_CLS."""
    return get_peft_model(model, LoraConfig(r=r, lora_alpha=alpha, target_modules=["query", "value"],
                                            lora_dropout=0.0, task_type="SEQ_CLS"))


def copy_into_peft(ours, peft_model):
    """Copy A and B of every LoRALinear of `ours` into the peft layer of the same name. Returns the number of layers copied."""
    count = 0
    inner = peft_model.base_model.model
    with torch.no_grad():
        for name, mod in ours.named_modules():
            if isinstance(mod, LoRALinear):
                layer = inner.get_submodule(name)
                layer.lora_A["default"].weight.copy_(mod.A)
                layer.lora_B["default"].weight.copy_(mod.B)
                count += 1
    return count
