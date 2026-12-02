## Hint 1

Apply the chain rule to `y = x + F(x)`. What is the derivative of `x` with respect to itself? Now multiply three such factors and expand
the product: which term survives no matter how small the `∂F/∂x` are?

## Hint 2

Degradation is about the **training** error. Ask: does a 56-layer plain network *have* weights that would make it at least as good as a
20-layer one? If yes, why does gradient descent not find them, and what would those extra layers have to compute? What weights does a
residual block need to compute exactly that?
