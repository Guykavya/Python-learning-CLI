## Hint 1

For step decay: how many times has the rate been halved by step 29? By step 30? Which Python operator turns `t` into "number of
completed blocks of 30"?

## Hint 2

For the cosine: what is `cos(0)`, and what is `cos(π)`? So what does `½(1 + cos(π t / T))` do as `t` goes from 0 to `T`? Scale that
by `(lr0 − lr_min)` and lift it by `lr_min`.

## Hint 3

```text
step_decay:     return lr0 * drop ** (t // every)
cosine:         return lr_min + 0.5 * (lr0 - lr_min) * (1 + cos(pi * t / T))
warmup_cosine:  if t < warm: return lr0 * (t + 1) / warm
                else:        return cosine(t - warm, T - warm, lr0)      # the cosine restarts its clock at the end of warm-up
```
