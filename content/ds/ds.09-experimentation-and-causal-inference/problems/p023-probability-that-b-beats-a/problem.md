# Probability that B beats A

Chapter section 9.1. With a Beta posterior for each arm, "how likely is the treatment to be better?" is a question about the difference of two random variables. Answer it by **sampling**.

Write `bayes_ab(x_c, n_c, x_t, n_t, a=1.0, b=1.0, draws=100_000, seed=0)`:

- `r = np.random.default_rng(seed)`; draw `p_c = r.beta(a + x_c, b + n_c − x_c, draws)` and then `p_t = r.beta(a + x_t, b + n_t − x_t, draws)` (in this order); `diff = p_t − p_c`;
- return a dict with `p_better` = `mean(diff > 0)`, `mean_lift` = `mean(diff)`, `ci` = the tuple of the 2.5% and 97.5% quantiles of `diff`, `loss_ship` = `mean(max(−diff, 0))` (the expected loss if we **ship** and the treatment is actually worse) and `loss_hold` = `mean(max(diff, 0))` (the expected loss if we **do not ship** and it was better).

A decision-theoretic rule: ship when `loss_ship` is smaller than the cost you tolerate. The tests check symmetric data (≈ 0.5, within the Monte-Carlo error), the chapter's example (0.919) and the identity `mean_lift = loss_hold − loss_ship`.

## Example (chapter, flat prior)

```text
1,000 / 10,000 against 1,060 / 10,000:  P(treatment better) 0.919, mean lift +0.0060, 95% interval [-0.0024, +0.0144], loss if we ship 0.00016, loss if we do not 0.00617
```
