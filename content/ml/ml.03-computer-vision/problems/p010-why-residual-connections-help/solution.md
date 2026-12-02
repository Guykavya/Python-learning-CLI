## Walk-through

The argument has one formula at its centre: `∂(x + F(x))/∂x = I + ∂F/∂x`. A product of such factors always contains the term `I`, so the
loss can always reach the first layer; a product of plain Jacobians `Π ∂F/∂x` has no such term and shrinks exponentially when each factor
is a little smaller than 1. The measured table (section 4.4) is that formula in numbers. The same identity term explains degradation:
residual blocks can represent "do nothing" with zero weights, so adding blocks never makes the *training* problem harder. Projection
shortcuts give up a little of this, which is why they appear only at stage boundaries. And none of it helps when the problem is the data
rather than the depth, which is the honest conclusion of section 4.5.
