## Hint 1

Write the first layer as `z = x W + b`. If `x` is 50 times larger and `W` is unchanged, how large is `z`? What does softmax do with
logits of size 50? Now write the gradient of the loss with respect to `W`: which factor in it is `x`?

## Hint 2

Adam's update is `lr · m / (sqrt(v) + eps)`: what happens to it if every gradient of one parameter is 50 times larger? For point 3,
ask: if the mean and std were computed on train **and** test data, what would the model have "seen" about the test set?
