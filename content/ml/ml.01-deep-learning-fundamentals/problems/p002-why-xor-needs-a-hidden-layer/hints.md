## Hint 1

Where does a logistic regression switch from predicting 0 to predicting 1? What shape is the set of points where `w · x + b = 0`?

## Hint 2

Multiply out `(X W1 + b1) W2 + b2`. Can you write it as `X W + c` for some single `W` and `c`? Then push the four XOR points through
the OR and AND units of section 1.1 and plot where they land.
