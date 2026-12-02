## Walk-through

The answer is one chain of cause and effect. Input scale → pre-activation and logit scale → over-confident random softmax → initial loss
far above ln C. Input scale → first-layer gradient scale (it contains `x` as a factor) → gradients of very different sizes in different
layers → no single SGD learning rate works → unstable steps, dead ReLUs, chance accuracy. Adam rescales each parameter's step by its own
gradient size, so it hides much of the imbalance (one batch can still be memorised), which is why "overfit one batch" alone does not
reveal this bug; the input statistics in `diagnose` do. Normalising restores the scale the initialisation assumes, and must use
training statistics only, stored and reused everywhere the model is applied.
