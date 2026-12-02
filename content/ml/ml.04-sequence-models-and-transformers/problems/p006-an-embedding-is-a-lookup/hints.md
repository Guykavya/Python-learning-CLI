## Hint 1

What does `table[torch.tensor([2, 5])]` return? What happens when the index tensor has two dimensions? Try it in a REPL.

## Hint 2

`F.one_hot(ids, V)` adds a last axis of size `V`; `@` multiplies the last axis of the left tensor with the first axis of `table`. For
the gradient: the loss is a sum, so every use of a row adds ones to that row's gradient. Which rows are never touched?

## Hint 3

```text
embed:          return table[ids]
embed_one_hot:  return one_hot(ids, V).to(table.dtype) @ table
rows_with_gradient: w = table.detach().clone().requires_grad_(True); embed(ids, w).sum().backward()
                    return [i for i in range(V) if w.grad[i] has any non-zero entry]
```
