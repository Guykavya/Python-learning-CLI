# The bigram table, learned

Chapter section 3.3. The simplest neural language model is `logits = W[x_t]`: a `(V, V)` table whose row for the current token holds the
scores of the next token. Trained with cross-entropy it must converge to the **counted** bigram probabilities, so its loss must reach
the count-based loss. That match checks the loss, the targets and the training loop all at once.

Write in `solution.py`:

- `class BigramLM(nn.Module)` with `BigramLM(V)`: one `nn.Embedding(V, V)` stored as `self.table`; `forward(x)` returns `self.table(x)`
  (ids `(B, T)` → logits `(B, T, V)`).
- `train_bigram(data, V, steps=150, lr=0.5, seed=0)`: `data` is a 1-D `torch.long` tensor. Call `torch.manual_seed(seed)`, build a
  `BigramLM(V)`, then train it **full batch** on every pair: inputs `data[:-1]`, targets `data[1:]`, loss `F.cross_entropy`, optimiser
  `torch.optim.Adam(lr=lr)`, `steps` updates. Return the model.

The test compares the trained model's loss on the training pairs with the best possible bigram loss, computed by counting:
`-mean(ln(count(a, b) / count(a)))` over the same pairs. It must be within **0.02** on three seeds (measured: about 0.0002 on a
4,000-character slice of the chapter's corpus).

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
data = torch.tensor([0, 1, 0, 1, 0, 2])          # counts: 0 -> 1 twice, 0 -> 2 once; 1 -> 0 twice
m = train_bigram(data, V=3)
F.softmax(m(torch.tensor([0, 1])), -1)           # rows close to [0, 2/3, 1/3] and [1, 0, 0]
```
