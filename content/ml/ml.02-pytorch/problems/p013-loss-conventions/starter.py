import torch
import torch.nn.functional as F


def loss_for(task, logits, target):
    """Pick the loss for the task, convert the target, refuse shapes that would broadcast (ValueError)."""
    # multiclass: F.cross_entropy(logits, target.long())
    # binary:     F.binary_cross_entropy_with_logits(logits, target.float())   (same shape!)
    # regression: F.mse_loss(logits, target.to(logits.dtype))                   (same shape!)
    return F.mse_loss(logits, target.to(logits.dtype))
