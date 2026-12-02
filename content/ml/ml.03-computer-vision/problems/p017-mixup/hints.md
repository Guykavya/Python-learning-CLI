## Hint 1

Which two random things does one mixup step need, and how many of each per batch? How do you turn the labels `y` into one-hot rows so
that you can mix them with the same `λ` as the images?

## Hint 2

`lam = float(rng.beta(alpha, alpha))`, `perm = torch.from_numpy(rng.permutation(len(x)))`. `F.one_hot(y, n_classes).float()` gives the
one-hot rows; `onehot[perm]` are the partners' rows. The soft loss per example is `-(targets * F.log_softmax(logits, 1)).sum(1)`.

## Hint 3

```text
lam  = float(rng.beta(alpha, alpha)); perm = torch.from_numpy(rng.permutation(N)).long()
x_mix  = lam * x + (1 - lam) * x[perm]
oh     = one_hot(y, n_classes).float()
y_soft = lam * oh + (1 - lam) * oh[perm]
soft_cross_entropy = mean over rows of -(targets * log_softmax(logits, dim=1)).sum(dim=1)
```
