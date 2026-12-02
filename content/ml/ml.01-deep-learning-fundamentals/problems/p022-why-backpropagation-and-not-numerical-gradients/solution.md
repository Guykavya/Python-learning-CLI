## Walk-through

A strong answer has two halves. First the cost argument: chain rule → the arriving gradient `dZ` is shared by every parameter below →
two matrix products per layer → cost ≈ a small multiple of one forward pass, versus `2P` forward passes for finite differences. Second
the trust argument: the numerical gradient is slow but derivation-free, so it is the independent referee for hand-written backward
code, valid only in float64, with central differences, on small nets and away from ReLU kinks.

The chapter's measured ratio (about 900) is below `2P = 5,556` because the two timings do not count only matrix work: the
backward pass has its own fixed Python overhead, and a pass this tiny is dominated by it. The growth with `P` is the point:
the numerical gradient costs `2P` forward passes, so it grows with every parameter added, while backpropagation stays a few passes.
