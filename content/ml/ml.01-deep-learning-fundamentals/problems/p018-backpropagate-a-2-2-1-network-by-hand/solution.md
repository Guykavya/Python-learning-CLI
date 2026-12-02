## Walk-through

**Forward.**

- `z1[0] = 1.0·0.4 + 0.5·0.2 + 0.0 = 0.5`, `z1[1] = 1.0·(−0.3) + 0.5·0.6 + 0.1 = 0.1` → `z1 = 0.5000 0.1000`
- `a1 = [tanh 0.5, tanh 0.1] = [0.462117, 0.099668]` → `0.4621 0.0997`
- `z2 = 0.462117·1.0 + 0.099668·(−2.0) + 0.5 = 0.762781` → `0.7628`
- `loss = ½ (0.762781 − 1)² = ½ · 0.056273 = 0.028136` → `0.0281`

**Backward.**

- `dz2 = z2 − y = −0.237219` → `−0.2372` (the output is too low, so the gradient is negative)
- `dW2 = a1 · dz2 = [0.462117·(−0.237219), 0.099668·(−0.237219)] = [−0.109623, −0.023643]` → `−0.1096 −0.0236`
- `db2 = dz2` → `−0.2372`
- `da1 = dz2 · W2ᵀ = [−0.237219·1.0, −0.237219·(−2.0)] = [−0.237219, 0.474438]` → `−0.2372 0.4744`
- `1 − a1² = [1 − 0.213552, 1 − 0.009934] = [0.786448, 0.990066]`
- `dz1 = [−0.237219·0.786448, 0.474438·0.990066] = [−0.186560, 0.469725]` → `−0.1866 0.4697`
- `dW1 = xᵀ dz1`: row 0 is `1.0 · dz1 = [−0.186560, 0.469725]`, row 1 is `0.5 · dz1 = [−0.093280, 0.234862]`
  → `−0.1866 0.4697 −0.0933 0.2349`
- `db1 = dz1` → `−0.1866 0.4697`

## Why it is right

Each gradient has the shape of its parameter, and each is the chain rule from the loss down: a weight's gradient is "the input it
multiplies" times "the gradient arriving at its output". A quick check: `dW1[1, :]` is exactly half of `dW1[0, :]` because `x[1]` is
half of `x[0]`. Unit 1 is barely saturated here (`1 − a1² ≈ 0.99`), unlike the chapter's example, so its gradient passes almost unchanged.

## Check with code

Run the program: the 11 lines must match yours. The chapter's referee (section 6.2) would confirm the same four parameter gradients
with PyTorch's autograd.
