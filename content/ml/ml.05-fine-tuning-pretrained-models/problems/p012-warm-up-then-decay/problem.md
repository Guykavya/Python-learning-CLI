# Warm-up then decay

Chapter sections 4.1 and 4.2. `get_linear_schedule_with_warmup(opt, warmup_steps, total_steps)` multiplies the learning rate by a
factor that rises linearly from 0 during the warm-up and then falls linearly to 0 at the last step. The program below writes that
formula out (it is the formula the library uses), for a tiny run: 64 examples, batches of 32, 5 epochs, peak rate `1e-3`, warm-up
fraction 0.25.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import math


def lr_at(step, peak, warmup, total):
    if step < warmup:
        return peak * step / warmup
    return peak * max(0.0, (total - step) / (total - warmup))


n, bs, epochs, peak = 64, 32, 5, 1e-3
total = epochs * math.ceil(n / bs)
warmup = int(0.25 * total)
print("steps", total, "warmup", warmup)
for step in range(total):
    print(step, f"{lr_at(step, peak, warmup, total):.6f}")
```

`step` is the number of optimiser steps already taken: the rate printed for step 0 is the one used by the very first update.

## Example

With `warmup = 0` the first line after the header would be `0 0.001000`: no warm-up, full rate from the start.

## After you answer

What is the learning rate of the very first update here? Why is that harmless, and why would a run with a total of 3 steps and
`warmup = 2` hardly train at all?
