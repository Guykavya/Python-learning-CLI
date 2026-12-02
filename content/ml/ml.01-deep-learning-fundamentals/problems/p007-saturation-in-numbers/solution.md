## Walk-through

| z | sigmoid(z) | 1 − sigmoid(z) | derivative | printed |
|---|---|---|---|---|
| 0 | 0.5 | 0.5 | 0.25 | `0.5000`, `0.2500` |
| 2 | 0.880797 | 0.119203 | 0.104994 | `0.8808`, `0.1050` |
| 5 | 0.993307 | 0.006693 | 0.006648 | `0.9933`, `0.0066` |
| 10 | 0.9999546 | 0.0000454 | 0.0000454 | `1.0000`, `0.0000` |

The product loop: `0.104994` → `0.011024` → `0.0011574` → `0.00012152` → `0.000012759`, printed `1.05e-01`, `1.10e-02`, `1.16e-03`,
`1.22e-04`, `1.28e-05`. ReLU's local derivative for `z = 2` is 1 in every layer: `1.00e+00`.

## The lesson

The sigmoid derivative is at most 0.25, and it collapses once `|z|` is a few units (0.0066 at 5, 0.00005 at 10). Through 5 layers at a
modest `z = 2` the activations alone shrink the gradient about 80,000 times (1 / 1.28e-05). This is the **vanishing-gradient** problem.
ReLU adds no shrinking factor of its own on the active side; what remains is the effect of the weights, which section 9 controls with
a good initialisation.
