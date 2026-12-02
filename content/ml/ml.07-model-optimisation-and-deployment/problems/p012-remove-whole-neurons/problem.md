# Remove whole neurons

Chapter section 4.4. **Structured pruning** removes whole hidden units, so the matrices themselves become smaller and every runtime
benefits. Removing unit `j` of the first hidden layer means two things: drop **row `j`** of layer 1's weight (and its bias), and drop
**column `j`** of layer 2's weight (its input from that unit).

Write `prune_neurons(model, keep)` for `model = nn.Sequential(Linear, ReLU, Linear, ReLU, Linear)`:

1. Rank the units of the **first** hidden layer by the L2 norm of their incoming weights (`model[0].weight.norm(dim=1)`) and keep the
   `keep` largest. Keep them in their **original order**.
2. Return a **new** `nn.Sequential` of the same layer pattern: layer 1 is `Linear(in, keep)`, layer 2 is `Linear(keep, h2)` (with all its
   units), layer 3 is copied unchanged. Copy the kept rows, biases and columns. Call `.eval()` on the result.
3. The original model must not change and the new one must own its weights.

Use `torch` only (no scikit-learn, pandas).

## Example

```python
m = nn.Sequential(nn.Linear(6, 12), nn.ReLU(), nn.Linear(12, 7), nn.ReLU(), nn.Linear(7, 4))
p = prune_neurons(m, 5)
[tuple(l.weight.shape) for l in p if isinstance(l, nn.Linear)]     # [(5, 6), (7, 5), (4, 7)]
```
