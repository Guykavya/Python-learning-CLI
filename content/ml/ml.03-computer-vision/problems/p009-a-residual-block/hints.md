## Hint 1

When can `x` and `F(x)` be added without any help? What has to happen to `x` when `F` halves the height and width, or changes the
number of channels?

## Hint 2

A `1x1` convolution with the same stride as the first conv of `F` gives `x` exactly the shape of `F(x)`, and changes the channels. It
has no bias because the batch norm after it has its own shift. Decide which shortcut to build in `__init__`, not in `forward`.

## Hint 3

```text
__init__: self.f = Sequential(conv3x3(c_in->c_out, stride), BN, ReLU, conv3x3(c_out->c_out), BN)
          if stride == 1 and c_in == c_out: self.shortcut = Identity()
          else: self.shortcut = Sequential(conv1x1(c_in->c_out, stride), BN)
forward:  return relu(self.shortcut(x) + self.f(x))
```
