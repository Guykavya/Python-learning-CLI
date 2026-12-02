# Learning rate against number of trees

Chapter section 8.3. Boost towards a single target value `y = 8` starting from `F = 0`. Each stage's tree can fit the residual exactly (one
value), so the stage adds `learning_rate × residual`. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
y = 8.0
for lr in [1.0, 0.5, 0.1]:
    F = 0.0
    path = []
    for stage in range(3):
        residual = y - F
        F = F + lr * residual
        path.append(round(F, 3))
    print(f"lr={lr}: {path}, gap left {round(y - F, 3)}")
print("gap after n stages = 8 * (1 - lr) ** n, so lr=0.5 after 10 stages:", round(8 * 0.5 ** 10, 4))
```

## Example

With `lr = 0.25` the first stage gives `F = 0 + 0.25 · 8 = 2.0`, leaving a gap of 6.

## After you answer

If `lr = 1.0` closes the gap at once, why do practitioners use 0.1 or smaller with more trees?
