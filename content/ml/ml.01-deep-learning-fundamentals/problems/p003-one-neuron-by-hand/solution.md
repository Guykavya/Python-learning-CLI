## Walk-through

| row | x | w · x | z = w · x + 0.25 | relu(z) |
|---|---|---|---|---|
| 0 | [1, 2] | 0.5 − 2 = −1.5 | −1.25 | 0 |
| 1 | [2, 0.5] | 1 − 0.5 = 0.5 | 0.75 | 0.75 |
| 2 | [−2, −1] | −1 + 1 = 0 | 0.25 | 0.25 |

Two rows have a positive output. The mean is `(0 + 0.75 + 0.25) / 3 = 0.3333…`, printed `0.333`.

## The lesson

A neuron is a dot product plus a bias, followed by a non-linearity. It fires most for inputs in the direction of `w` (large first
input, small or negative second input). ReLU throws away everything below zero, so row 0 contributes nothing and, during training,
would send no gradient back through this unit. With `b = −10` all three rows would be 0: a **dead** unit.
