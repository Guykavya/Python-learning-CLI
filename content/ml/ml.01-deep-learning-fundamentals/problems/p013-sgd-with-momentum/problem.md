# SGD with momentum

Chapter sections 5.1 and 5.2. Every optimiser in the chapter shares one interface: it holds a **list of parameter arrays**, and
`step(grads)` updates those arrays **in place** (the network keeps references to the same arrays, so rebinding a name would leave
the network's weights unchanged). The base class is given in `solution.py`:

```python
class Optimizer:
    def __init__(self, params, lr):
        self.params, self.lr, self.t = params, lr, 0

    def step(self, grads):
        self.t += 1
        for i, (p, g) in enumerate(zip(self.params, grads)):
            p -= self._update(i, g)          # in place
```

Write `SGD(params, lr=0.01, momentum=0.0)`, a subclass of `Optimizer`. It keeps one velocity array per parameter (zeros at the
start) and its `_update(i, g)` returns the amount to subtract:

```text
v_i = momentum * v_i + g          (PyTorch's convention)
return lr * v_i
```

With `momentum=0` this is plain SGD: `p -= lr * g`.

## Example

`f(w) = w²`, so the gradient is `2w`. Start at `w = 1`, `lr = 0.1`, `momentum = 0.9`:

```text
step 1: g = 2.0    v = 2.0                  w = 1    - 0.1*2.0  = 0.8
step 2: g = 1.6    v = 0.9*2.0  + 1.6 = 3.4  w = 0.8  - 0.1*3.4  = 0.46
step 3: g = 0.92   v = 0.9*3.4 + 0.92 = 3.98 w = 0.46 - 0.1*3.98 = 0.062
```

Plain SGD (`momentum=0`) from the same start gives `0.8, 0.64, 0.512`.
