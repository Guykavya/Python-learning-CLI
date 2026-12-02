## Hint 1

How many times has `sched.step()` been called when epoch `e` prints its line? After how many calls does `StepLR(step_size=2)` halve
the rate for the first time?

## Hint 2

At the print of epoch `e`, `sched.step()` has run `e` times, so `lr = lr0 * 0.5 ** (e // 2)`. Both groups follow the same rule with
their own `lr0`. The last line comes after 6 calls.

## Hint 3

```text
e:     0    1    2    3    4    5    after(6)
e//2:  0    0    1    1    2    2    3
lr0=0.8: 0.8 0.8 0.4 0.4 0.2 0.2 0.1
lr0=0.1: 0.1 0.1 0.05 0.05 0.025 0.025 0.0125
```
