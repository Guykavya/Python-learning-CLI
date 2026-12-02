# Evaluation beyond accuracy

Chapter section 6.4 (and ds.04). Accuracy hides **which** classes fail. A confusion matrix counts, for each true class `i` and
predicted class `j`, how many examples were true `i` and predicted `j`. Row `i` sums to the number of examples of class `i`.

Write three functions in torch (no pandas, no sklearn: with torch they exceed the course's memory cap):

1. `confusion(pred, y, n)`: `pred` and `y` are `long` tensors of the same length with values `0 .. n-1`. Return an `(n, n)` `long`
   tensor `cm` with `cm[i, j]` = number of examples with true class `i` and prediction `j`. All `n` classes appear, even unused ones.
2. `recall(cm)`: float tensor `(n,)`, `cm[i, i] / (row i sum)`, and **0** for a class with no true examples.
3. `precision(cm)`: float tensor `(n,)`, `cm[i, i] / (column i sum)`, and **0** for a class that is never predicted.

Never return `nan`.

## Example

```python
y    = torch.tensor([0, 0, 1, 1, 1, 2])
pred = torch.tensor([0, 1, 1, 1, 0, 1])
cm = confusion(pred, y, 4)
cm.tolist()          # [[1, 1, 0, 0], [1, 2, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]]
recall(cm).tolist()      # [0.5, 0.6667, 0.0, 0.0]     class 3 has no examples -> 0
precision(cm).tolist()   # [0.5, 0.5, 0.0, 0.0]        classes 2 and 3 never predicted -> 0
```
