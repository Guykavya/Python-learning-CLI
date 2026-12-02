## Hint 1

Print `list(model.parameters())` for the starter. Why is it empty, even though `forward` works? What does `nn.Module.__setattr__` do
with an attribute that is an `nn.Module`, and what does it do with a Python list?

## Hint 2

Build a Python list of layers inside `__init__` (Linear, then ReLU and maybe Dropout after every hidden Linear) and store
`nn.Sequential(*layers)` as an attribute. The index of the last Linear is `len(sizes) - 2`.

## Hint 3

```text
layers = []
for i, (a, b) in enumerate(pairs of sizes):
    layers += [Linear(a, b)]
    if i is not the last: layers += [ReLU()] (+ [Dropout(p)] if p > 0)
self.net = Sequential(*layers)
forward: return self.net(x)
```
