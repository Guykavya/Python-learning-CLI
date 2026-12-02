## Hint 1

For each snippet, ask: is the result a tensor that remembers how it was made (`grad_fn`)? If not, where was the chain from `w` to the
loss broken? If yes, did something change a value that the backward pass will read later?

## Hint 2

Cases 1 and 2 cut the graph (no `grad_fn`). Case 3a is caught immediately; case 3b is caught later, at `backward()`, because `exp`
saved its output. Case 4 gives no error at all: which parameters end up with `.grad is None`?
