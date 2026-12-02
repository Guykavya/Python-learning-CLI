## Walk-through

When epoch `e` prints, `sched.step()` has run `e` times, so the rate is `lr0 · 0.5^(e // 2)`:

| epoch | `e // 2` | group 0 (`lr0 = 0.8`) | group 1 (`lr0 = 0.1`) |
|---|---|---|---|
| 0, 1 | 0 | 0.8000 | 0.1000 |
| 2, 3 | 1 | 0.4000 | 0.0500 |
| 4, 5 | 2 | 0.2000 | 0.0250 |
| after (6 steps) | 3 | 0.1000 | 0.0125 |

## The lesson

A scheduler changes `param_groups[i]["lr"]` for **every group**, keeping their ratio (here 8 : 1). `StepLR`'s rule is
`lr(e) = lr0 · gamma^(floor(e / step_size))`, so a quarter of the starting rate first appears at epoch 4. Calling `scheduler.step()`
before `optimizer.step()` shifts the whole schedule one step early (PyTorch warns about it), so the first epoch never uses `lr0`.
