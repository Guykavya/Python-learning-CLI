## Walk-through

The measured norms (while writing this problem) were about 0.029, 1.03, 3.62 and 9.73 for `C` = 0.01, 1, 100 and 10⁶.

1. Sorting the keys by norm gives `[0.01, 1, 100, 1000000.0]`: a weaker penalty always allows larger weights.
2. `C = 0.01`: one "gradient step from zero" gives `|w| ≈ 0.01 · 3 = 0.03`, below 0.1: `True`.
3. The norms increase with `C`: `True`.
4. On separable data the penalised optimum keeps growing with `C` (here about like `log C`): 9.73 > 2 × 3.62: `True`.
5. `x₁ > 0` exactly for the class-1 rows: `True`.

## The lesson

Small `C` = strong penalty = cautious model near 0. Large `C` approaches plain maximum likelihood, and on separable data plain maximum
likelihood has **no** finite answer: the weights would grow without limit (and the solver would warn that it did not converge). The default
penalty is one reason scikit-learn's logistic regression always returns a sensible model.
