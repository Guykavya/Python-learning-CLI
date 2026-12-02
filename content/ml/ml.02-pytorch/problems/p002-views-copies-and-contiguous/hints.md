## Hint 1

Draw the six memory cells of `t` in a row: `0 1 2 3 4 5`. `v` reads the same cells as a 3×2 grid. Which cell is `v[0, 1]`? Then which
operations later in the program make new cells (copies) and which reuse these six?

## Hint 2

Copies: `clone()` and `tt.reshape(6)` (a transpose is not contiguous, so the reshape cannot be a view). Views: `view`, `t()`,
`t.reshape(3, 2)` (t is contiguous). `tt.t()` reads the cells column by column: row `i` of `tt` is column `i` of `t`.

## Hint 3

```text
after v[0,1] = 10      t cells: 0 10 2 3 4 5
c = copy + 100         t unchanged; c row 0 = 100 110 102
tt = columns of t      [[0,3],[10,4],[2,5]], not contiguous
r = copy of tt, r[0] = -1, t[0,0] stays 0
s = view of t, +1 everywhere
```
