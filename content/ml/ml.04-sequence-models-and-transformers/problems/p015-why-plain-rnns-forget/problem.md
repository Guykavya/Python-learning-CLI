# Why plain RNNs forget

Chapter sections 4.3, 5.1 and 5.2. We take a randomly initialised recurrent layer (input size 8, hidden size 32, a batch of 16
sequences of 80 steps), put a loss on the **last** output only, and measure the ratio `|gradient at input step 0| / |gradient at input
step 79|` (the same measurement as in problem 17). Float32, PyTorch's default initialisation:

| model | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| tanh RNN | 2.5e-22 | 3.9e-22 | 2.2e-22 |
| LSTM | 6.3e-17 | 1.5e-17 | 3.0e-17 |
| LSTM, forget-gate bias = 1 | 1.7e-07 | 1.7e-07 | 4.1e-07 |

Answer in `answer.md`, in your own words, with a formula where it helps:

1. Write `∂h_t / ∂h_(t-1)` for the tanh RNN. What happens to a product of 79 such factors, and why does it make the first column tiny?
   What would happen if the largest singular value of `W_hh` were well above 1?
2. Why does a tiny gradient at step 0 mean the network **cannot learn** that the loss depends on the first token, even with unlimited
   training?
3. Write the LSTM cell-state update. Along the path `c_(t-1) → c_t`, by what is the gradient multiplied? Why is that "additive path"
   different from the RNN's path?
4. The default LSTM is still at 1e-17. Why does it forget at initialisation, and why does a forget-gate bias of 1 help (by about ten
   orders of magnitude)? Which slice of `bias_ih_l0` is the forget gate in PyTorch?
5. What does the table **not** prove? (Think of the chapter's memory experiment of section 5.3, and of what training can change.)

## Example

A good answer to part 1 might start: "For `h_t = tanh(W_ih x_t + W_hh h_(t-1) + b)`, the Jacobian is
`diag(1 - h_t²) W_hh`. Backpropagating from step 79 to step 0 multiplies 79 of them ..."

## After you answer

Compare with the model answer and tick the checklist.
