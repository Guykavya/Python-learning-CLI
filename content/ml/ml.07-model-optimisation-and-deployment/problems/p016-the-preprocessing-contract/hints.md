## Hint 1

Which tensors have to be part of the exported file without being trained? What does PyTorch call a tensor that belongs to the module's
state but is not a parameter?

## Hint 2

Convert `mean` and `std` to float32 tensors (`torch.as_tensor(value, dtype=torch.float32)`) and register them with the names the
problem gives. In `forward`, do the subtraction and the division with the buffers, and pass the result to `self.inner`.

## Hint 3

```text
__init__: self.inner = inner
          self.register_buffer("mean", torch.as_tensor(mean, dtype=torch.float32))
          self.register_buffer("std",  torch.as_tensor(std,  dtype=torch.float32))
forward(x): return self.inner((x - self.mean) / self.std)
```
