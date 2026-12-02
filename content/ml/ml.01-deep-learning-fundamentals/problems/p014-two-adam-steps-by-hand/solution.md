## Walk-through

| | step 1 (g = 0.5) | step 2 (g = 0.25) |
|---|---|---|
| m | 0.1 · 0.5 = 0.05 | 0.9 · 0.05 + 0.1 · 0.25 = 0.07 |
| v | 0.001 · 0.25 = 0.00025 | 0.999 · 0.00025 + 0.001 · 0.0625 = 0.00031225 → `0.00031` |
| m_hat | 0.05 / 0.1 = 0.5 | 0.07 / 0.19 = 0.368421 → `0.36842` |
| v_hat | 0.00025 / 0.001 = 0.25 | 0.00031225 / 0.001999 = 0.156203 → `0.15620` |
| step | 0.1 · 0.5 / 0.5 = 0.1 (minus a hair for eps) | 0.1 · 0.368421 / 0.395225 = 0.093218 → `0.09322` |
| w | 1 − 0.1 = 0.9 | 0.9 − 0.093218 = 0.806782 → `0.80678` |

## The lesson

At `t = 1` the corrections give `m_hat = g` and `v_hat = g²`, so the step is `lr · g / |g| = lr`: the first Adam step has size `lr`
in every coordinate, whatever the scale of the gradient. That is why Adam's `lr` is a step size in parameter units, and why a
warm-up helps in the first steps (section 5.5). Without bias correction the first step would be `0.1 · 0.05 / √0.00025 = 0.316`,
more than three times `lr`, because `v` is pulled towards 0 much more strongly than `m`. When the gradient shrinks (0.5 → 0.25),
the step shrinks less than in proportion (0.1 → 0.093), because the running averages still remember the larger gradient.
