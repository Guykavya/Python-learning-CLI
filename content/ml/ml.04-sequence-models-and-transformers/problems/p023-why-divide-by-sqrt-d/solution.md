## Walk-through

A dot product of `d` independent unit-variance terms has variance `d`. The softmax is sensitive to the *absolute* size of score
differences, so wide heads produce almost one-hot rows, and a one-hot softmax passes almost no gradient back to the scores. Dividing by
`√d` keeps the variance at 1 for any width, which keeps attention in the range where it both averages and learns. The table shows all
three effects: std ≈ `√d`, max weight → 1 and entropy → 0 without scaling, and the same healthy numbers at every `d` with it.
