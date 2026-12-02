## Hint 1

At `t = 1`, what is `m̂`? (`(1 − β1)·g / (1 − β1) = g`.) And `sqrt(v̂)`? So what is `m̂ / sqrt(v̂)` for `g = 10` and for `g = −0.09`?

## Hint 2

Where does each kind of decay enter? L2 changes `g` **before** `m` and `v` are updated, so Adam rescales it. Decoupled decay is a
separate term in the final line, after the division by `sqrt(v̂) + eps`.

## Hint 3

```text
w = copy of w0; m = v = zeros
for t in 1..steps:
    g = grad_fn(w) + l2*w
    m = b1*m + (1-b1)*g;   v = b2*v + (1-b2)*g*g
    mh = m/(1-b1**t);      vh = v/(1-b2**t)
    w = w - lr*mh/(sqrt(vh)+eps) - lr*wd*w
return w
```
