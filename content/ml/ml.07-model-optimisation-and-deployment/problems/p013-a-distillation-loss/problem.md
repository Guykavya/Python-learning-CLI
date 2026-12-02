# A distillation loss

Chapter section 4.5. In **knowledge distillation** a small **student** learns from a big **teacher**. The loss mixes the teacher's soft
probabilities with the true labels:

```text
loss = alpha * T^2 * KL( softmax(teacher / T) || softmax(student / T) )  +  (1 - alpha) * cross_entropy(student, y)
```

`T` (temperature) softens both distributions so the small probabilities become visible; the `T^2` keeps the size of the gradient
comparable across temperatures. The hard term uses the student's **raw** logits (no division by `T`).

Write `kd_loss(student_logits, teacher_logits, y, T=3.0, alpha=0.7)` for logits of shape `(batch, classes)` and integer labels `y`.
Use `F.kl_div(log_probabilities_of_student, probabilities_of_teacher, reduction="batchmean")`. The teacher is **fixed**: no gradient may
reach it. (Note the direction of the mix: `alpha = 0` is plain cross-entropy, `alpha = 1` is the soft term only.)

Use `torch` only (no scikit-learn, pandas).

## Example

```python
s = torch.zeros(1, 2)                                   # student: [0.5, 0.5] at any temperature
t = torch.tensor([[2 * math.log(3), 0.0]])              # teacher at T = 2: softmax([ln 3, 0]) = [0.75, 0.25]
kd_loss(s, t, torch.tensor([0]), T=2.0, alpha=1.0)      # 4 * (0.75 ln 1.5 + 0.25 ln 0.5) = 0.5232
```
