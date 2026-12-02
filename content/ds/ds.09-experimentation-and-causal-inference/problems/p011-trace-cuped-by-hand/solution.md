## Walk-through

`θ = 149/70 = 2.13`. Adjusted values: `[15.64, 18.39, 14.13, 16.87, 14.61, 17.36]`. Control mean 14.80, treatment mean 17.54: effect 2.74. Raw: 19.67 − 12.67 = 7.00.

## The lesson

By chance the treated users had higher past spend (mean `x` of 8 against 6), and past spend predicts current spend, so the raw difference of 7.00 is partly **imbalance**. CUPED removes the part of `y` explained by `x`, which both reduces noise and corrects chance imbalance. (`θ` is computed from the pooled data, which includes the treatment effect: that is why it is not exactly 2.00 here, and why the chapter notes the estimate stays unbiased in expectation, not in every single sample.)
