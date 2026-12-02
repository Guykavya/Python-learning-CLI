- Using the sum of squared errors without dividing by `n` consistently: the gain is then scaled differently per node (still the same
  ranking within a node, but easy to get wrong when mixing terms).
- Predicting the median: that is the right leaf value for absolute error, not for squared error.
- Stopping on "pure" with `y` compared exactly (`==`) on floats; use `np.allclose` or compare to the first value.
