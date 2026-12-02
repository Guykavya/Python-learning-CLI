import torch
import torch.nn.functional as F


def kd_loss(student_logits, teacher_logits, y, T=3.0, alpha=0.7):
    """alpha * T^2 * KL(teacher_T || student_T) + (1 - alpha) * cross_entropy(student, y). The teacher is fixed."""
    raise NotImplementedError
