import torch
from torch import nn


def clip_and_step(model, opt, max_norm):
    total = nn.utils.clip_grad_norm_(model.parameters(), max_norm)
    opt.step()
    return float(total)
