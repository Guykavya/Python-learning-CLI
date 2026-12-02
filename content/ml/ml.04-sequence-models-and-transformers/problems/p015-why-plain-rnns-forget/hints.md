## Hint 1

Differentiate `h_t = tanh(a_t)` with `a_t = W_ih x_t + W_hh h_(t-1) + b` with respect to `h_(t-1)`. What is the derivative of tanh, and
how large can it be? Now multiply 79 of them.

## Hint 2

For the LSTM, differentiate `c_t = f_t ⊙ c_(t-1) + i_t ⊙ g_t` with respect to `c_(t-1)`, treating the gates as given. What is
`σ(0)`? What is `0.5^79`? What is `σ(1)`?

## Hint 3

Structure: (1) Jacobian and exponential decay/growth; (2) no gradient, no learning; (3) cell update and the factor `f`; (4) `σ(0) = 0.5`,
`σ(1) ≈ 0.73`, slice `[H:2H]`; (5) initialisation versus training, with the memory experiment as evidence.
