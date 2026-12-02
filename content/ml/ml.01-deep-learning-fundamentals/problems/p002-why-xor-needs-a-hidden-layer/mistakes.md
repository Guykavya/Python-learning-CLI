- Saying "XOR needs more layers" without saying **why**: the reason is the non-linearity, not the number of layers. Two linear layers
  are still linear.
- Saying the logistic regression "did not train long enough": no amount of training can draw a curved boundary with one linear score.
- Forgetting the biases in the composition argument: they fold into one bias `b1 W2 + b2`, so they do not rescue linearity.
- Thinking the activation must be ReLU or sigmoid in particular: any non-linear function works; the chapter's example uses a step.
