# Parameters and buffers

Chapter section 3.2. A **buffer** is a tensor that is part of a model's state (saved in `state_dict`, moved by `.to()` and `.double()`)
but is **not** trained: it is not in `parameters()`. Batch norm's running mean is the classic example. A buffer is created with
`self.register_buffer(name, tensor)`; a plain tensor attribute is not saved or moved.

Write `class RunningMean(nn.Module)` with `RunningMean(dim, momentum=0.1)`:

- A buffer named **`mean`**, shape `(dim,)`, starting at zeros. No parameters at all.
- `forward(x)` with `x` of shape `(N, dim)`:
  - in **train mode**, first update the buffer without recording a graph:
    `mean = (1 - momentum) * mean + momentum * x.mean(0)`;
  - in **eval mode**, do not change the buffer;
  - in both modes return `x - mean` (with the buffer as it is after the update).

## Example

```python
m = RunningMean(2, momentum=0.5)
x = torch.tensor([[2.0, 4.0], [4.0, 8.0]])          # batch mean [3, 6]
m(x)                                               # mean -> 0.5*0 + 0.5*[3, 6] = [1.5, 3.0];  returns [[0.5, 1.0], [2.5, 5.0]]
m.eval(); m(x); m.mean.tolist()                    # [1.5, 3.0]   (unchanged in eval mode)
list(m.state_dict())                               # ['mean']
list(m.parameters())                               # []
```
