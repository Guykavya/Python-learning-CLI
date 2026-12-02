# Attention by hand

Chapter sections 6.1 and 6.2. Attention computes, for every query `i`, scores `q_i · k_j` against every key, divides them by `√d`, turns
each row into weights with a softmax, and returns the weighted average of the values:

```
out_i = Σ_j softmax_j(q_i · k_j / √d) · v_j
```

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import math

import torch
import torch.nn.functional as F

q = torch.tensor([[1.0, 1.0], [2.0, 0.0]])          # one query per token (2 tokens, d = 2)
k = torch.tensor([[1.0, 0.0], [1.0, 2.0]])
v = torch.tensor([[10.0, 0.0], [0.0, 10.0]])


def show(name, m):
    for i, row in enumerate(m.tolist()):
        print(name, i, " ".join(f"{x:.3f}" for x in row))


scores = q @ k.T
show("scores", scores)
scaled = scores / math.sqrt(q.shape[-1])
show("scaled", scaled)
w = F.softmax(scaled, dim=-1)
show("weights", w)
show("output", w @ v)
mask = torch.tril(torch.ones(2, 2, dtype=torch.bool))
show("causal", F.softmax(scaled.masked_fill(~mask, float("-inf")), dim=-1))
```

Useful values: `√2 = 1.41421`, `1/√2 = 0.70711`, `e^1.41421 = 4.11325`. For two scores `a` and `b`, softmax gives
`1 / (1 + e^(b - a))` to the first and the rest to the second. `exp(-inf) = 0`.

## Example

With one token only, the weight is always `1.000`: a softmax over a single score is 1, whatever the score.

## After you answer

Without the division by `√d`, what would the weights of row 0 be? Is the layer more or less "decided"?
