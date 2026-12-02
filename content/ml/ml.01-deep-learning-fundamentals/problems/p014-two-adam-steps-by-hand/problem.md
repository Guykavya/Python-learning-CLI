# Two Adam steps by hand

Chapter sections 5.2 and 5.4. Adam keeps a running mean of the gradients (`m`, the first moment) and of the squared gradients (`v`,
the second moment). Both start at 0, so in the first steps they are far too small; dividing by `1 − β^t` (**bias correction**) undoes
that. Here you follow one parameter through two steps.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first; a calculator helps.

```python
import math

w, m, v = 1.0, 0.0, 0.0
lr, beta1, beta2, eps = 0.1, 0.9, 0.999, 1e-8

for t, g in [(1, 0.5), (2, 0.25)]:
    m = beta1 * m + (1 - beta1) * g
    v = beta2 * v + (1 - beta2) * g * g
    m_hat = m / (1 - beta1 ** t)
    v_hat = v / (1 - beta2 ** t)
    step = lr * m_hat / (math.sqrt(v_hat) + eps)
    w = w - step
    print(f"t={t}: m={m:.5f} v={v:.5f} m_hat={m_hat:.5f} v_hat={v_hat:.5f}")
    print(f"t={t}: step={step:.5f} w={w:.5f}")
```

Useful values: `0.9² = 0.81`, `0.999² = 0.998001`, `√0.25 = 0.5`. `eps = 1e-8` is far too small to show at 5 decimals.

## Example

With a single gradient `g = 2.0` (instead of `0.5`) the first line would read
`t=1: m=0.20000 v=0.00400 m_hat=2.00000 v_hat=4.00000`.

## After you answer

- The first step has size `lr` whatever the gradient was (`0.5` here, `2.0` in the example). Why?
- Without bias correction, how big would the first step be? (Compute `lr · m / √v` with the raw `m` and `v`.)
