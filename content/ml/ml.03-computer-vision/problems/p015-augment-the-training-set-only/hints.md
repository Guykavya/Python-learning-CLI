## Hint 1

What does `__getitem__` do with `self.train`? Then: in which mode is the model when `evaluate` is called right after training, and
which two kinds of layer behave differently in that mode?

## Hint 2

The dataset needs one `if`. `evaluate` needs `model.eval()` before the loop (dropout off, batch norm uses its running statistics instead
of the batch's, and stops updating them) and, as good practice, `torch.no_grad()` so no graph is built.

## Hint 3

```text
__getitem__: x = self.X[i]; if self.train: x = random_shift(x, self.gen); return x, int(self.y[i])
evaluate:    model.eval()
             with torch.no_grad(): loop over the loader and count correct predictions
```
