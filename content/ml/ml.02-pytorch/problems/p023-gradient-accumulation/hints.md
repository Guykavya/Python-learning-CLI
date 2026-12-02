## Hint 1

A mean loss over 16 examples already divides by 16. If you add the gradients of four such losses, what do you get compared with one
mean over 64 examples? By which number is it too large?

## Hint 2

Clear first (`model.zero_grad()`), because `.grad` adds onto whatever is there. Then for each micro-batch: `loss = loss_fn(...) / k`,
`loss.backward()`, and add `loss.item()` to a running total.

## Hint 3

```text
model.zero_grad()
size = N // k
for i in range(k):
    xb, yb = slice i of X, y
    loss = loss_fn(model(xb), yb) / k
    loss.backward()
    total += loss.item()
return total
```
