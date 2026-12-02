# Things autograd cannot see

Chapter sections 2.3 and 2.6. Autograd records operations on tensors. Anything that leaves the world of tensors, or changes a tensor
that the graph still needs, either **silently** cuts the gradient or raises an error at `backward()` time.

For each of the four snippets, write in `answer.md`: (a) what happens (error, or which gradient is missing or wrong), (b) **why**, in
terms of the graph, and (c) the fix.

```python
w = torch.tensor([2.0], requires_grad=True)

# 1. .item()
loss = torch.tensor(w.item() ** 2)

# 2. a NumPy round trip
loss = torch.from_numpy(np.square(w.detach().numpy())).sum()

# 3. in place on a leaf, and on a saved value
w.add_(1.0)                      # 3a
b = torch.exp(w); b.mul_(2.0)    # 3b, then b.sum().backward()

# 4. detach in the middle of a model
h = layer1(x).detach()
loss = loss_fn(layer2(h), y)
```

## Example

A good answer to case 1 starts like: "`.item()` returns a Python float, so `loss` is a brand-new tensor with no `grad_fn` ..."

## After you answer

Compare with the model answer and tick the checklist. Then think of a place where `.detach()` is **wanted** (section 2.3 and the EMA
target of problem p007 give two).
