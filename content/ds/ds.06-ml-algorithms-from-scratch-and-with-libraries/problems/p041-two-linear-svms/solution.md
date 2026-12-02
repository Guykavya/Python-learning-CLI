## Walk-through

The parameters print as their defaults: `squared_hinge`, `l2`, `1`. `SVC` has no `loss` key. Both `C` defaults are `1.0`, so `True`.
`squared` is `True` and `penalised_b` is `True` (1 < 10), so the objectives differ: `False`. The last line shows the two parameters set on
the new object: `hinge 100`.

## The lesson

Two solvers can disagree because they solve different problems, not because one is wrong. `LinearSVC`'s squared hinge punishes violations
quadratically and its intercept is a penalised weight on a constant column of value `intercept_scaling`. With `loss="hinge"` and a large
`intercept_scaling` the learned weight on that column is tiny, so its penalty becomes negligible, and `LinearSVC` reproduces `SVC` (the
chapter matched it to four decimals). Always check **which objective** a solver minimises before comparing numbers.
