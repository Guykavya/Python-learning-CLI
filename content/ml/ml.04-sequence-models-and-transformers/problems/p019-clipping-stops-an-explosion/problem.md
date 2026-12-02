# Clipping stops an explosion

Chapter section 4.4. Vanishing gradients are a modelling problem; **exploding** gradients are a numerical one with a cheap cure: if the
global gradient norm exceeds a threshold, rescale the whole gradient to that threshold. The direction is kept; only the step is bounded.

Write `train_steps(model, x, y, steps=50, lr=0.1, clip=None)` in `solution.py`:

- `model(x)` maps ids `(B, T)` to logits `(B, T, V)`; `y` holds the targets `(B, T)`.
- Use `torch.optim.SGD(model.parameters(), lr=lr)` (no momentum) and **full batch**: every step uses the same `x, y`.
- Each step: loss = `F.cross_entropy` over all `B·T` positions; `zero_grad`; `backward`; if `clip` is not `None`, call
  `torch.nn.utils.clip_grad_norm_(model.parameters(), clip)` **between `backward` and `step`**; `step`.
- Return the list of the `steps` loss values as Python floats (each recorded at its step, before the update). Do not stop early: after
  an explosion the values are simply `inf` or `nan`.

The test builds a small character model with a **ReLU** RNN (nothing bounds a ReLU, unlike tanh) and multiplies its recurrent weights by
3. Measured on seeds 0, 1 and 2: without clipping the loss is `inf`/`nan` within 2 steps; with `clip=1.0` it stays finite for all 50 steps
and ends below where it started.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
class TinyLM(nn.Module):                 # the test's model
    def __init__(self, V=12, D=8, H=32):
        super().__init__()
        self.emb = nn.Embedding(V, D)
        self.rnn = nn.RNN(D, H, batch_first=True, nonlinearity="relu")
        self.out = nn.Linear(H, V)
    def forward(self, x):
        return self.out(self.rnn(self.emb(x))[0])

torch.manual_seed(0)
m = TinyLM()
with torch.no_grad():
    m.rnn.weight_hh_l0.mul_(3.0)
g = torch.Generator().manual_seed(0)
x, y = torch.randint(0, 12, (16, 40), generator=g), torch.randint(0, 12, (16, 40), generator=g)
losses = train_steps(m, x, y, clip=1.0)
len(losses), losses[0], losses[-1]       # (50, about 23.0, about 2.39)
```

Without `clip` the third value of the list is already `nan`.
