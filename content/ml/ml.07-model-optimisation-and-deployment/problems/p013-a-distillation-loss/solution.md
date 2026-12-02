## Approach

Two losses, one per kind of supervision. The **hard** term is the usual cross-entropy against the label. The **soft** term is the
Kullback-Leibler divergence between the teacher's and the student's distributions at temperature `T`: it is zero when they agree and
grows when the student disagrees with how the teacher spreads its belief over the wrong classes. The factor `T^2` compensates for the
fact that dividing the logits by `T` shrinks the gradients by about `1 / T^2`. Detaching the teacher states that it is a fixed target.

## Code

```python
import torch
import torch.nn.functional as F


def kd_loss(student_logits, teacher_logits, y, T=3.0, alpha=0.7):
    """alpha * T^2 * KL(teacher_T || student_T) + (1 - alpha) * cross_entropy(student, y). The teacher is fixed."""
    soft = F.kl_div(F.log_softmax(student_logits / T, dim=1),
                    F.softmax(teacher_logits.detach() / T, dim=1),
                    reduction="batchmean") * T * T
    hard = F.cross_entropy(student_logits, y)
    return alpha * soft + (1 - alpha) * hard
```

## Complexity

`O(batch * classes)` time and memory per call; the teacher's forward pass (usually the expensive part) is done once per batch, and can
be cached if the teacher and the data do not change.

## Another way

Distil from intermediate features (the hidden layer) as well, or match only the logits with a mean squared error (the original "logit
matching" of Ba and Caruana). The chapter measured that on the easy digits task distillation did **not** beat a plain student; it pays
on hard tasks with a much stronger teacher.
