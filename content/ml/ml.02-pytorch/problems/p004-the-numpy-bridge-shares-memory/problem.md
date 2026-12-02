# The NumPy bridge shares memory

Chapter section 1.5. On the CPU, `torch.from_numpy(a)` and `t.numpy()` **share memory** with the other object: no copy. `torch.tensor(a)`
always **copies**. Changing the dtype (`.float()` on a float64 tensor) has to make new memory, because the numbers are stored differently.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import numpy as np
import torch

n = np.array([1.0, 2.0, 3.0])
shared = torch.from_numpy(n)
copied = torch.tensor(n)
n[0] = 10.0
print(shared.tolist(), copied.tolist())

shared.mul_(2)
print(n.tolist())

back = copied.numpy()
back[1] = -5.0
print(copied.tolist())

f = torch.from_numpy(n).float()
f[2] = 0.0
print(n.tolist(), f.tolist())
print(shared.dtype == torch.float64, f.dtype == torch.float32)
```

## Example

For `m = np.zeros(2); s = torch.from_numpy(m); s[1] = 7.0; print(m.tolist())` the line is `[0.0, 7.0]`: the tensor and the array are
two views of the same two numbers.

## After you answer

A data pipeline normalises a NumPy array in place **after** building a tensor with `from_numpy`. What does the model then see?
