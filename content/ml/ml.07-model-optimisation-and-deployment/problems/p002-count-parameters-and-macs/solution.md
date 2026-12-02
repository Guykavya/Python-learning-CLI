## Approach

`count_params` is one line because every parameter is a tensor with a size. `count_macs` has to **simulate the shapes**: a convolution's
cost depends on the size of its output, and that size depends on the layers before it (padding, stride, pooling). So the function walks
through the layers once, adds the MACs of the `Linear` and `Conv2d` layers, and updates a `shape` after every layer that changes it.

## Code

```python
from torch import nn


def count_params(model):
    """Number of parameters (weights and biases)."""
    return sum(p.numel() for p in model.parameters())


def count_macs(model, input_shape):
    """Multiply-accumulates for ONE example. input_shape has no batch dimension: (n,) or (channels, height, width)."""
    shape = tuple(input_shape)
    total = 0
    for layer in model:
        if isinstance(layer, nn.Linear):
            total += layer.in_features * layer.out_features
            shape = (layer.out_features,)
        elif isinstance(layer, nn.Conv2d):
            c, h, w = shape
            kh, kw = layer.kernel_size
            sh, sw = layer.stride
            ph, pw = layer.padding
            out_h = (h + 2 * ph - kh) // sh + 1
            out_w = (w + 2 * pw - kw) // sw + 1
            total += out_h * out_w * layer.out_channels * (c // layer.groups) * kh * kw
            shape = (layer.out_channels, out_h, out_w)
        elif isinstance(layer, nn.MaxPool2d):
            c, h, w = shape
            k = layer.kernel_size
            k = k if isinstance(k, int) else k[0]
            shape = (c, h // k, w // k)
        elif isinstance(layer, nn.Flatten):
            n = 1
            for s in shape:
                n *= s
            shape = (n,)
    return total
```

## Complexity

Time `O(number of layers)`; no tensor is created, so memory is constant. This is the point: you can budget a model before training it.

## Another way

Libraries such as `thop` or `fvcore` count FLOPs by running a forward pass with hooks. That works for any layer type, but needs an input
tensor and a library; the arithmetic version is exact for the layers you listed and teaches where the numbers come from.
