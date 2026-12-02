## Walk-through

Pairs of `"abab"`: `ab`, `ba`, `ab`. So `a` is followed by `b` twice (`ctx[a] = 2`), `b` by `a` once (`ctx[b] = 1`); the last `b` has
no successor. Rows: `a -> [0, 2]`, `b -> [1, 0]`.

| k | p(b\|a) | p(a\|b) | p(a\|a) | train loss | held-out `"baa"` loss |
|---|---|---|---|---|---|
| 1 | 3/4 | 2/3 | 1/4 | (2·0.287682 + 0.405465) / 3 = **0.3269** | (0.405465 + 1.386294) / 2 = **0.8959** |
| 0 | 1 | 1 | 0 | 0.0000 | `inf` (one pair has probability 0) |

Uniform guess: `ln V = ln 2 = 0.6931`.

## The lesson

Without smoothing (`k = 0`) the model is perfect on its training text and **infinitely** bad on new text, because one unseen pair has
probability 0. Smoothing gives up a little on training (0.3269 instead of 0) to stay finite everywhere. Note also that the smoothed
model is *worse than a uniform guess* on this held-out text (0.8959 > 0.6931): two characters of training text are not enough to learn
anything that transfers. Choose `k` on held-out text, as the chapter's table does.
