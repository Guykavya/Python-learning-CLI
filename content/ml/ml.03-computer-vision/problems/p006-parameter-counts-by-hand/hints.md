## Hint 1

For each layer, what is the shape of the weight tensor `(C_out, C_in / groups, k, k)`, and is there a bias of size `C_out`? What are
the learned parameters of a batch-norm layer, and are its running statistics parameters?

## Hint 2

The depthwise layer's weight is `(32, 1, 3, 3)`: each of the 32 filters sees one channel. A `1x1` conv is `C_out x C_in` weights plus
`C_out` biases. `BatchNorm2d(C)` learns a scale and a shift per channel; `running_mean` and `running_var` are buffers.

## Hint 3

```text
16·3·9 + 16 | 32·16·1 + 32 | 32·1·9 + 32 | 64·32·9 | (32·1·9) + (64·32 + 64) | 2·64
```
