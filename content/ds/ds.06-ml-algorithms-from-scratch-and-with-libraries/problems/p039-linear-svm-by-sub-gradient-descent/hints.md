## Hint 1

For a violating point the hinge `1 − y(w·x + b)` has slope `−y x` with respect to `w` and `−y` with respect to `b`; for the others the slope is
0. The penalty `½‖w‖²` adds `w`. Why does the last iterate keep jumping, and what does averaging do about it?

## Hint 2

```text
y = where(y > 0, 1, -1); w = zeros(d); b = 0; avg = zeros; count = 0
for t in 1..iters:
    viol = y*(X@w + b) < 1
    gw = w - C*(y[viol, None]*X[viol]).sum(0); gb = -C*y[viol].sum()
    step = 1/(t + 100); w -= step*gw; b -= step*gb*0.5
    if t > iters//2: count += 1; w_avg += (w - w_avg)/count; b_avg += (b - b_avg)/count
```
