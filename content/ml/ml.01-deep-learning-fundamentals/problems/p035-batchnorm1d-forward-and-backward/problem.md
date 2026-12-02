# BatchNorm1d forward and backward

Chapter sections 11.1 and 11.2. Batch normalisation standardises every feature over the mini-batch, then lets the network rescale
it with learned `γ` and `β`. It behaves differently in training and evaluation, and its backward pass has a coupling term because
every output depends on the whole batch. Build the layer.

The starter gives the attributes: `gamma` (ones), `beta` (zeros), `dgamma`, `dbeta`, `running_mean` (zeros), `running_var` (ones),
`momentum`, `eps`, and `params()` / `grads()`. Write `forward(x, train=True)` and `backward(dout)` for `x` of shape `(N, n)`:

**Training** (`train=True`):

```text
N < 2                          -> raise ValueError (one example has no variance)
μ = x.mean(0)                  σ² = x.var(0)            (biased: divide by N)
x̂ = (x − μ) / sqrt(σ² + eps)   y = γ · x̂ + β
running_mean = (1 − momentum) · running_mean + momentum · μ
running_var  = (1 − momentum) · running_var  + momentum · σ² · N / (N − 1)     (UNBIASED, as PyTorch does)
```

**Evaluation** (`train=False`): `x̂ = (x − running_mean) / sqrt(running_var + eps)`, `y = γ · x̂ + β`; nothing is updated, and a
batch of one row is fine.

**Backward** (after a training forward), with `dx̂ = dout · γ` and `inv_std = 1 / sqrt(σ² + eps)`:

```text
dgamma = Σ_batch dout · x̂       dbeta = Σ_batch dout
dx     = inv_std / N · ( N · dx̂ − Σ_batch dx̂ − x̂ · Σ_batch (dx̂ · x̂) )
```

Store `dgamma` and `dbeta` on the object and return `dx`.

## Example

```text
bn = BatchNorm1d(2)
bn.forward(np.array([[1.0, 2.0], [3.0, 6.0]]))   -> about [[-1, -1], [1, 1]]
bn.running_mean                                    -> [0.2, 0.4]     (0.1 · [2, 4])
bn.running_var                                     -> [1.1, 1.7]     (0.9 · 1 + 0.1 · [2, 8])
bn.forward(np.array([[1.2, 2.4]]), train=False)   -> [[0.9535, 1.5339]]   ((1.2 − 0.2)/sqrt(1.1 + 1e-5), ...)
```

The tests check `dx`, `dgamma` and `dbeta` against central finite differences (relative error below 1e-5) on three seeds.
