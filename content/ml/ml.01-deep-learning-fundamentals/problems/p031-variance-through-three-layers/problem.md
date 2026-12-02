# Variance through three layers

Chapter section 9.2. No randomness here: only the formula behind Xavier and He. For a layer `z = Σ w_j a_j` with `fan_in` inputs,
zero-mean weights of standard deviation `std`, and inputs whose mean square is `q = E[a²]`:

```text
Var(z) = fan_in · std² · q
```

The activation then keeps a share `gain` of that: `gain = 0.5` for ReLU (it zeroes half of a symmetric signal, so
`E[relu(z)²] = ½ Var(z)`), `gain = 1` for a linear layer. So each layer multiplies `q` by `factor = fan_in · std² · gain`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import math

layers = [
    ("relu, He", 100, math.sqrt(2 / 100), 0.5),
    ("relu, std 0.05", 200, 0.05, 0.5),
    ("linear, Xavier", 50, math.sqrt(2 / (50 + 150)), 1.0),
]
q = 1.0
print(f"input: q {q:.3f}")
for name, fan_in, std, gain in layers:
    factor = fan_in * std ** 2 * gain
    q = q * factor
    if q < 0.5:
        verdict = "shrinking"
    elif q > 2.0:
        verdict = "growing"
    else:
        verdict = "healthy"
    print(f"{name}: factor {factor:.3f}, q {q:.3f}, rms {math.sqrt(q):.3f} ({verdict})")
print(f"layer 2 needs std {math.sqrt(1 / (200 * 0.5)):.3f} to keep q at 1")
```

Formatting reminder: `:.3f` rounds to three decimals (`0.35355` prints as `0.354`). `math.sqrt(2 / 100) ** 2` is `0.02` up to a
rounding error far below the third decimal.

## Example

A layer `("x", 10, 0.5, 1.0)` applied to `q = 1.0` would print `x: factor 2.500, q 2.500, rms 1.581 (growing)`.

## After you answer

- Which single number in the table would you change to make layer 2 healthy, and to what? (The last line tells you.)
- Layer 3 uses a correct Xavier initialisation, yet it still halves `q`. Why? (Look at its fan-out.)
