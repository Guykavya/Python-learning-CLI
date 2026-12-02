## Walk-through

Ordinal with your order small < medium < large: small 0, large 2, medium 1, small 0. One-hot columns are `blue, green, red`: red is `[0,0,1]`, blue `[1,0,0]`, red `[0,0,1]`, green `[0,1,0]`. The unseen colour pink is all zeros because of `handle_unknown="ignore"`. A new `large` is coded 2.0 with the learned order.

## The lesson

A code is only honest when the categories really have an order. For `colour` a single number would tell a linear model that green is "between" blue and red; one-hot columns make no such claim.
