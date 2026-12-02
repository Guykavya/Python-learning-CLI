## Walk-through

- `p = 0.8`: totals 0.40 (< 0.8), 0.70 (< 0.8), 0.85 (≥ 0.8): keep `a, b, c`. Normaliser `0.85`: `0.40/0.85 = 0.4706 → 0.47`, `0.30/0.85 = 0.3529 → 0.35`, `0.15/0.85 = 0.1765 → 0.18`. Printed `0.8 3 kept: {'a': 0.47, 'b': 0.35, 'c': 0.18}`.
- `p = 0.4`: the first total is `0.40 ≥ 0.4`: keep only `a`, normaliser 0.40: `1.0`. Printed `0.4 1 kept: {'a': 1.0}`.

## The lesson

The nucleus is the **smallest** set whose mass reaches `p`, and the token that crosses the line is included, so the kept mass is `0.85`, not `0.80`. After the cut the probabilities are scaled up (`a` goes from 0.40 to 0.47): the unlikely tail (`d`, `e`, `f`: 0.15 in total) can no longer be drawn at all, which is the point of the filter.
