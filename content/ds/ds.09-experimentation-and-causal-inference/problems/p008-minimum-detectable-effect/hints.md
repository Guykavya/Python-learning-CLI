## Hint 1

`n_per_arm_prop(p1, δ)` falls when `δ` grows. If at a trial `δ` the formula asks for more users than you have (`> n`), is the trial effect too small or too big? That is all bisection needs.

## Hint 2

```text
lo, hi = tiny, 0.5            (n_needed(lo) > n, n_needed(hi) < n)
repeat 60-100 times: mid = (lo+hi)/2;  if n_per_arm_prop(p1, mid) > n: lo = mid  else: hi = mid
return (lo + hi)/2
```
