# Why residual connections help

Chapter sections 4.3 and 4.4. In section 4.4 the chapter built two 30-layer networks of `tanh` layers with the same weights, one plain and
one with a skip connection around every layer, and measured the norm of the gradient that reaches the **first** layer:

| depth | plain: grad norm, layer 1 | residual: grad norm, layer 1 |
|---|---|---|
| 5 | 8.38e-03 | 1.20e+00 |
| 15 | 1.70e-05 | 3.32e+00 |
| 30 | 1.01e-08 | 6.74e+00 |
| 60 | 1.46e-15 | 2.43e+01 |

Answer in `answer.md`, in your own words, with a formula where it helps:

1. Write the derivative of one residual block `y = x + F(x)` with respect to `x`, and the gradient that reaches layer 1 of a stack of
   `L` blocks. Compare it with a plain stack `y = F(x)`. Use this to explain the two columns of the table.
2. Why does the **residual** column grow with depth in this experiment? Is that a problem, and what do real ResNets have that this toy
   lacks?
3. The **degradation problem**: before ResNets, a 56-layer plain network had a higher **training** error than a 20-layer one. Why is
   this not overfitting, and why is "add layers that do nothing" hard for a plain stack but easy for a residual block?
4. When a block changes the shape (stride 2 or more channels), the shortcut becomes a `1x1` convolution. What does that cost the
   "identity path" argument, and why do networks still only change shape a few times?
5. Name one thing residual connections do **not** fix, with an example from this chapter.

## Example

A good answer to part 1 might start: "For one block, ∂y/∂x = I + ∂F/∂x. Multiplying L of these ..."

## After you answer

Compare with the model answer and tick the checklist.
