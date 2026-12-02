## Walk-through

| parameter | reached by the loss? | `requires_grad` | `grad is None` |
|---|---|---|---|
| `l1.weight`, `l1.bias` | no: only through the detached `h` | True | True |
| `l2.weight`, `l2.bias` | no: the detach is right after `l2` | True | True |
| `l3.weight` | yes | True | False |
| `l3.bias` | yes, but frozen | False | True |
| `skip.weight`, `skip.bias` | yes: the skip path never meets the detach | True | False |

Elements with a gradient: `l3.weight` 24 + `skip.weight` 12 + `skip.bias` 3 = 39. `zero_grad()` (with its default `set_to_none=True`)
sets every `.grad` back to `None`, so the last line is `True`.

## The lesson

"Which parameters have `grad is None` after one backward?" is the fastest test for a cut graph (the `diagnose` line "parameters with NO
gradient"). It separates three cases: cut off by a `detach` (True / True), frozen on purpose (False / True), and fine (True / False).
Trained as it is, this model would update only `l3.weight` and the `skip` layer; `l1` and `l2` would keep their random weights forever,
with no error and a mediocre accuracy.
