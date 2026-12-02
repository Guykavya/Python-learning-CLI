## Hint 1

Recite the five steps of a training iteration (section 6.1). Which one is missing? Then look at the running total: what type is
`loss * len(yb)`, and what does a tensor that came out of the forward pass carry with it?

## Hint 2

`optimizer.zero_grad()` belongs before `loss.backward()` in every batch. The running total should add a **number**:
`loss.item() * len(yb)`, and start from `0.0`.

## Hint 3

```text
for xb, yb in loader:
    optimizer.zero_grad()
    loss = loss_fn(model(xb), yb)
    loss.backward()
    optimizer.step()
    total += loss.item() * len(yb); n += len(yb)
history.append(total / n)
```
