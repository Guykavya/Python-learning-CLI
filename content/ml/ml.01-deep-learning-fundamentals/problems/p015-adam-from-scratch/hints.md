## Hint 1

What state must Adam remember between two calls of `step`? How many copies of it do you need when there are three parameter arrays
of different shapes? And how many times should the step counter `t` go up when one call updates three arrays?

## Hint 2

Two traps hide in one line. `self.params[i] = p - update` builds a new array: the caller's array never changes. And the weight decay
belongs **outside** the Adam fraction: `update = m̂ / (√v̂ + eps) + wd · p`, never `g + wd · p` fed into `m` and `v`.

## Hint 3

```text
__init__: store lr, betas, eps, wd; t = 0; m = [zeros like p for p in params]; v = same
step(grads):
    t += 1
    for i, (p, g) in enumerate(zip(params, grads)):
        m[i] = b1*m[i] + (1-b1)*g
        v[i] = b2*v[i] + (1-b2)*g**2
        mhat = m[i] / (1 - b1**t);  vhat = v[i] / (1 - b2**t)
        p -= lr * (mhat / (sqrt(vhat) + eps) + wd * p)
```
