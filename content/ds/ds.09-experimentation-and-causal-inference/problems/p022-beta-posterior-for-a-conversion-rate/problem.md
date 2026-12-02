# Beta posterior for a conversion rate

Chapter section 9.1. A Bayesian analysis treats the conversion rate `p` as unknown with a **prior** distribution and updates it with data. For conversion data the natural prior is a **Beta(a, b)**: after `x` successes in `n` trials the **posterior** is `Beta(a + x, b + n − x)`. `Beta(1, 1)` is the flat prior ("any rate is equally plausible").

Write `posterior(x, n, a=1.0, b=1.0)` returning a dict with:

- `a`, `b`: the posterior parameters;
- `mean`: the posterior mean `a / (a + b)` (with the posterior's own `a`, `b`);
- `ci_low`, `ci_high`: the **95% credible interval** from the 2.5% and 97.5% quantiles (`scipy.stats.beta.ppf`).

Raise `ValueError` if `x` is not in `0 … n`, `n` is negative, or `a` or `b` is not positive.

## Example

```text
posterior(0, 100):  Beta(1, 101), mean 0.0098, 95% interval [0.0003, 0.0359]    <- with no conversion seen, the upper bound is still above zero
posterior(100, 1000, a=10, b=90): Beta(110, 990)        (a prior worth 100 users at 10%)
```
