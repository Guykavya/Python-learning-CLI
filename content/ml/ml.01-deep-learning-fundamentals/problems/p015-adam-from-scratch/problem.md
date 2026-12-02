# Adam from scratch

Chapter sections 5.2 and 5.4. Write the Adam optimiser with **decoupled weight decay** (the AdamW form) using the chapter's
optimiser interface: the optimiser holds a list of NumPy arrays and `step(grads)` changes those arrays **in place**.

```python
class Adam:
    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0): ...
    def step(self, grads): ...          # grads: a list of arrays, one per param, same shapes
```

For every parameter array `p` with gradient `g`, at step `t = 1, 2, 3, ...`:

```text
m = β1·m + (1 − β1)·g                     m and v start at zero, one pair per parameter array
v = β2·v + (1 − β2)·g²
m̂ = m / (1 − β1^t)      v̂ = v / (1 − β2^t)       bias correction
p -= lr · ( m̂ / (√v̂ + eps) + weight_decay · p )
```

Rules the tests check:

1. `t` counts **calls to `step`**, not parameter arrays: all arrays in one call use the same `t`.
2. Each parameter array has its **own** `m` and `v`, of its own shape.
3. The arrays in `params` are changed **in place** (`p -= ...` or `p[...] = ...`). The caller keeps references to them, so rebinding
   a new array (`self.params[i] = p - ...`) leaves the caller's arrays unchanged.
4. Weight decay is **decoupled**: it is added to the step (`+ weight_decay · p`, using `p` before this step), not to the gradient.
   With a zero gradient, Adam with weight decay shrinks every weight by the factor `(1 − lr · weight_decay)` per step.

The test compares your optimiser with a slow, dictionary-based version over 50 steps on 3 arrays of different shapes, to `1e-12`.

## Example

```text
w = np.array([1.0]); opt = Adam([w], lr=0.1)
opt.step([np.array([0.5])])      ->  w is now [0.9]           (the first Adam step is about lr: m̂ = g, v̂ = g²)
opt.step([np.array([0.25])])     ->  w is now about [0.80678]
```
