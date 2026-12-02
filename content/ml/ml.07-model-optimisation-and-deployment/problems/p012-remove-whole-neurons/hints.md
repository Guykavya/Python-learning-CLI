## Hint 1

Which rows (of which matrix) and which columns (of which matrix) belong to hidden unit `j` of layer 1? In PyTorch the weight of
`Linear(in, out)` has the shape `(out, in)`.

## Hint 2

First find the indices: norm of each row of `l0.weight`, take the `keep` largest, then sort the indices so the order is preserved. Then
build the smaller layers and copy with `weight[idx]` for rows and `weight[:, idx]` for columns, inside `torch.no_grad()`.

## Hint 3

```text
idx = l0.weight.norm(dim=1).argsort(descending=True)[:keep].sort().values
new = Sequential(Linear(in, keep), ReLU, Linear(keep, h2), ReLU, Linear(h2, out))
new[0].weight <- l0.weight[idx];  new[0].bias <- l0.bias[idx]
new[2].weight <- l2.weight[:, idx]; new[2].bias <- l2.bias
new[4] <- the last layer's weights unchanged
```
