# Find the dead ReLU units

Chapter section 3.3. A ReLU unit whose pre-activation is negative for **every** input outputs 0 on every example and gets gradient 0:
it can never learn again. A unit that is 0 on *some* examples is normal (that is how ReLU works) and is not dead.

Write `dead_units(H)`:

- `H` is the output of a ReLU layer, shape `(N, units)`: row = example, column = hidden unit. All values are `≥ 0`.
- A unit (a column) is **dead** if it is exactly `0` on every row.
- Return the **fraction** of dead units as a Python `float` between 0 and 1.

## Example

```text
H = [[0, 1, 0],
     [0, 0, 2],
     [0, 3, 0],
     [0, 0, 0]]
dead_units(H)  ->  0.3333...     column 0 is zero on all 4 rows; columns 1 and 2 fire at least once
```

The tests also build a real ReLU layer with bias −10 (every unit dead, answer 1.0) and a healthy one (answer 0.0).
