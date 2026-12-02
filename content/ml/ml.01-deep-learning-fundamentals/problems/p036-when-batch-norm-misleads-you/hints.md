## Hint 1

In training mode, what are `μ` and `x − μ` for a batch that contains a single example? What does `γ · x̂ + β` then return, whatever
the input was?

## Hint 2

The sample mean of 4 numbers is a noisy estimate of the true mean. Which two things does batch norm build from these estimates? (The
normalisation of this step, and the running averages used later.) Then ask which axis layer norm averages over.
