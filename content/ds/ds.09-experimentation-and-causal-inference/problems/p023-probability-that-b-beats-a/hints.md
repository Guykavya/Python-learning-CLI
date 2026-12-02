## Hint 1

Draw many possible conversion rates for each arm from its posterior, subtract them, and treat the result as a sample from the posterior of the **difference**. What is the share of positive differences? How do you turn `max(−d, 0)` into an expected loss?

## Hint 2

```text
p_c = rng.beta(a + x_c, b + n_c - x_c, draws);  p_t = rng.beta(a + x_t, b + n_t - x_t, draws);  d = p_t - p_c
p_better = mean(d > 0);  loss_ship = mean(maximum(-d, 0));  loss_hold = mean(maximum(d, 0))
```
