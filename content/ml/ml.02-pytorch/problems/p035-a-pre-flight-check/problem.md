# A pre-flight check

Chapter sections 10.3 and 10.4. Before a long training run, a few seconds of checks on **one batch** catch most bugs. The chapter's
`diagnose` printed numbers for a human to read. Here you turn it into **flags** a script can act on.

Write `preflight(model, loader, n_classes)` that looks at the **first batch** `xb, yb = next(iter(loader))` and returns a list of flag
names (strings, any order; an empty list means "all clear"):

| flag | raise it when |
|---|---|
| `"label_range"` | `yb` is not an integer tensor, or a label is `< 0` or `>= n_classes` |
| `"single_class"` | the batch has more than one example but only one distinct label |
| `"unnormalised"` | `abs(xb.mean()) > 5` or `xb.std() > 5` (the inputs are far from mean 0, std 1) |
| `"initial_loss"` | the cross-entropy of the untrained model on the batch differs from `ln(n_classes)` by more than 1.0 |
| `"no_grad"` | after one `backward()` of that loss, a parameter with `requires_grad=True` still has `.grad is None` |

Rules:

- If `"label_range"` is raised, **skip** the loss and gradient checks (the loss would crash on a bad label) but still run the others.
- Run the model in train mode for the loss check, and leave the model's **weights unchanged** (no optimiser step). Clear the gradients
  at the end (`model.zero_grad()`).
- A parameter frozen on purpose (`requires_grad=False`) is not a problem.

## Example

```text
healthy MLP, shuffled standardised data              -> []
labels 1..10 for n_classes=10                        -> ["label_range"]
loader over data sorted by label, no shuffle         -> ["single_class"]
inputs multiplied by 50 (model compensates)          -> ["unnormalised"]
last layer's bias set to [30, 0, ..., 0]             -> ["initial_loss"]     (loss ~ 30, ln 10 = 2.30)
a .detach() after the first layer in forward         -> ["no_grad"]
```

The tests build exactly these six setups; each broken one must raise **exactly** its own flag.
