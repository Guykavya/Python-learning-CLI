# Mixup

Chapter section 6.4. **Mixup** blends pairs of training images and their labels: `x = λ·x_a + (1 − λ)·x_b` with soft targets
`λ·onehot(y_a) + (1 − λ)·onehot(y_b)`, where `λ` is drawn from a `Beta(α, α)` distribution. The loss on soft targets is the
cross-entropy `−Σ_c t_c · log softmax(z)_c`, averaged over the batch, and it equals `λ·CE(z, y_a) + (1 − λ)·CE(z, y_b)`.

Write in `solution.py`:

- `mixup(x, y, n_classes, alpha, rng)`: `x` is a float batch `(N, ...)`, `y` integer labels `(N,)`, `rng` a
  `numpy.random.Generator`. Draw **one** `λ = rng.beta(alpha, alpha)` for the batch and a permutation `perm` of `0..N−1`
  (`rng.permutation(N)`); image `i` is mixed with image `perm[i]`. Return `(x_mix, y_soft, lam, perm)`: `x_mix` like `x`, `y_soft`
  float `(N, n_classes)`, `lam` a Python `float`, `perm` a `torch.long` tensor.
- `soft_cross_entropy(logits, targets)`: logits `(N, C)`, targets `(N, C)` rows of probabilities; return the mean soft-label
  cross-entropy as a 0-d tensor. Use `F.log_softmax`, not `log(softmax(...))`.

Do not change the inputs. Use only torch and NumPy (no scikit-learn, SciPy or pandas, M1).

## Example

```python
x = torch.tensor([[1.0, 0.0], [0.0, 1.0], [2.0, 2.0]]); y = torch.tensor([0, 1, 2])
x_mix, y_soft, lam, perm = mixup(x, y, 3, alpha=0.4, rng=np.random.default_rng(0))
# with this seed lam = 0.8954... and perm = tensor([2, 1, 0]); the rows of y_soft sum to 1:
y_soft.sum(1)                                     # tensor([1., 1., 1.])
torch.allclose(x_mix, lam * x + (1 - lam) * x[perm])                        # True
soft_cross_entropy(torch.zeros(1, 4), torch.tensor([[0.5, 0.5, 0.0, 0.0]]))   # tensor(1.3863) = ln 4
```

`perm` depends on how you draw it (`λ` first, then the permutation, gives the value above).
