# Different learning rates per part

Chapter section 8.4. When fine-tuning, the pretrained layers already hold good weights and need **small** steps; the new head starts from
random and needs **large** ones. PyTorch optimisers take a list of **parameter groups**, each a dict with its own `"lr"`.

Write `param_groups(model, lr_body, lr_head)` in `solution.py`. The model has a `head` attribute; the **body** is every parameter that is
not in `model.head` (usually `model.features`, but also any other parameter the model has). Return a list of dicts:

- `{"params": [...], "lr": lr_body}` first, then `{"params": [...], "lr": lr_head}`;
- `"params"` are **lists** (not generators), and contain only parameters with `requires_grad=True`: a frozen parameter is in no group;
- every trainable parameter is in exactly one group;
- leave out a group that would be empty (for example the body when it is completely frozen).

Use only torch (no scikit-learn, SciPy or pandas, M1).

## Example

```python
groups = param_groups(model, 1e-4, 1e-2)          # the chapter's SmallCNN(channels=(32, 64))
[g["lr"] for g in groups]                         # [0.0001, 0.01]
[len(g["params"]) for g in groups]                # [6, 2]: 2 conv weights + 2 BN weights + 2 BN biases | Linear weight and bias
opt = torch.optim.AdamW(groups)
```
