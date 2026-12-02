## Walk-through

| step | result |
|---|---|
| channel weights (mean gradient) | `[0.5, -0.125]` |
| weighted sum `0.5·A0 - 0.125·A1` | `[[0.0, 1.0], [-0.25, 2.0]]` |
| ReLU | `[[0.0, 1.0], [0.0, 2.0]]` |
| divided by the maximum 2.0 | `[[0.0, 0.5], [0.0, 1.0]]` |
| peak: flattened index 3 → `divmod(3, 2)` | `(1, 1)` |

## The lesson

The weight of a channel is how much the class score rises, on average, when that whole map rises. Channel 1 has a **negative** weight,
so wherever it is active it pulls the heat map down (the bottom-left becomes negative and is cut by the ReLU). Grad-CAM therefore shows
where the evidence **for** the class is, not where the network is merely active. The chapter's `grad_cam` (section 7.2) does exactly
these three lines after getting `A` and `G` from one forward and one backward pass.
