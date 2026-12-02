## Hint 1

The defaults are written in the objective box above the code: squared hinge, L2 penalty, intercept scaling 1. `SVC` has no `loss`
parameter (its loss is always the plain hinge). Both default to `C = 1.0`.

## Hint 2

`not squared and not penalised_b` is `True` only if **both** are false. With the defaults, `squared` is already `True`.
