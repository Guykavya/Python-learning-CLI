import torch
import torch.nn.functional as F


def loss_for(task, logits, target):
    if task == "multiclass":
        if logits.dim() != 2:
            raise ValueError(f"multiclass logits must be (N, C), got shape {tuple(logits.shape)}")
        if target.dim() != 1 or len(target) != len(logits):
            raise ValueError(f"multiclass target must be (N,) = ({len(logits)},), got {tuple(target.shape)} for logits {tuple(logits.shape)}")
        if target.is_floating_point():
            raise ValueError(f"multiclass target must hold integer class indices, got dtype {target.dtype}")
        return F.cross_entropy(logits, target.long())
    if task in ("binary", "regression"):
        if target.shape != logits.shape:
            raise ValueError(f"{task} target shape {tuple(target.shape)} differs from logits shape {tuple(logits.shape)}")
        if task == "binary":
            return F.binary_cross_entropy_with_logits(logits, target.to(logits.dtype))
        return F.mse_loss(logits, target.to(logits.dtype))
    raise ValueError(f"unknown task {task!r}: use 'multiclass', 'binary' or 'regression'")
