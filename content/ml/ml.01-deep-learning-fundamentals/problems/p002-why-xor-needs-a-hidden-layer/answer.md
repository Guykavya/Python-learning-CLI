## Model answer

A logistic regression scores a point with `w · x + b` and predicts class 1 when the score is above 0. The set where the score is 0
is a straight line in the plane (a hyperplane in general), so the model can only draw a **linear boundary**: one side is class 1,
the other class 0. XOR puts `(0,0)` and `(1,1)` in class 0 and `(0,1)`, `(1,0)` in class 1, at opposite corners of a square. Any line
that has both class-0 corners on one side also has the segment between them on that side, and that segment crosses the segment
between the two class-1 corners (they meet at `(0.5, 0.5)`). So no line works; the best a linear model can do is 3 of 4, and the
fitted one in the chapter gave up at 0.5.

Stacking linear layers does not help, because a **composition** of linear maps is linear:
`(X W1 + b1) W2 + b2 = X (W1 W2) + (b1 W2 + b2)`, which is one layer with weight `W1 W2`. Depth without a non-linearity buys nothing.

An **activation** between the layers breaks this algebra: `φ(X W1 + b1) W2` cannot be folded into one matrix. With the chapter's
units "x1 OR x2" and "x1 AND x2" (step activation), the points move to the hidden space `(OR, AND)`: `(0,0) -> (0,0)`,
`(0,1) -> (1,0)`, `(1,0) -> (1,0)`, `(1,1) -> (1,1)`. Now class 1 is exactly "OR on and AND off", and the line `OR - 2·AND - 0.5 = 0`
separates the classes. The hidden layer **re-represents** the data so that the last, linear layer can finish the job.

**Checklist: your answer should mention**
- [ ] ★ a single linear layer / logistic regression draws a **linear boundary** (a line or hyperplane)
- [ ] why no line separates the XOR corners (the two diagonals cross)
- [ ] ★ a **composition** of linear maps is linear: `W1 W2` is one matrix (biases fold in too)
- [ ] ★ the **activation** (non-linearity) between layers is what makes depth useful
- [ ] in the hidden space `(OR, AND)` the points become linearly separable: the hidden layer re-represents the data

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
