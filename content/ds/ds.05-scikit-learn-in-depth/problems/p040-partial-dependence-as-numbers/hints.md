## Hint 1

What must stay the same for every grid value? What must change in a **copy** of the table?

## Hint 2

```text
for v in grid:
    Xv = X.copy(); Xv[feature] = v
    value = predict(Xv).mean()
```
